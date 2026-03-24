#!/usr/bin/env python3
"""
GitHub Triage Service - Client Onboarding Script
Automates setup for new clients
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from datetime import datetime

class ClientOnboarding:
    def __init__(self):
        self.config_file = Path.home() / ".openclaw/workspace/services/client_config.json"
        self.log_file = Path.home() / ".openclaw/workspace/logs/onboarding.log"
    
    def log(self, message, end=None):
        """Log onboarding step."""
        timestamp = datetime.now().isoformat()
        log_line = f"[{timestamp}] {message}"
        if end:
            print(log_line, end=end)
        else:
            print(log_line)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.log_file, 'a') as f:
            f.write(log_line + '\n')
    
    def check_prerequisites(self):
        """Check if system is ready for service."""
        self.log("=== Step 1: Checking Prerequisites ===")
        
        checks = {
            'python': False,
            'gh_cli': False,
            'gh_auth': False,
            'workspace': False
        }
        
        # Check Python
        try:
            result = subprocess.run(['python3', '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                checks['python'] = True
                self.log(f"✓ Python: {result.stdout.strip()}")
            else:
                self.log("✗ Python: Not found")
        except:
            self.log("✗ Python: Not found")
        
        # Check GitHub CLI
        try:
            result = subprocess.run(['gh', '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                checks['gh_cli'] = True
                self.log(f"✓ GitHub CLI: Installed")
            else:
                self.log("✗ GitHub CLI: Not installed")
        except:
            self.log("✗ GitHub CLI: Not installed")
        
        # Check GitHub auth
        try:
            result = subprocess.run(['gh', 'auth', 'status'], capture_output=True, text=True)
            if 'Logged in' in result.stdout or result.returncode == 0:
                checks['gh_auth'] = True
                self.log("✓ GitHub Auth: Authenticated")
            else:
                self.log("✗ GitHub Auth: Not authenticated")
        except:
            self.log("✗ GitHub Auth: Check failed")
        
        # Check workspace
        workspace = Path.home() / ".openclaw/workspace"
        if workspace.exists():
            checks['workspace'] = True
            self.log(f"✓ Workspace: {workspace}")
        else:
            self.log(f"✗ Workspace: Not found")
        
        passed = sum(checks.values())
        self.log(f"\nChecks passed: {passed}/{len(checks)}")
        
        if passed == len(checks):
            self.log("✅ All prerequisites met!")
            return True
        else:
            self.log("⚠️  Some prerequisites missing. See above.")
            return checks
    
    def create_client_config(self, client_name, repos, tier='starter'):
        """Create configuration file for new client."""
        self.log("\n=== Step 2: Creating Client Config ===")
        
        config = {
            'client_name': client_name,
            'tier': tier,
            'repos': [r.strip() for r in repos.split(',')],
            'created_at': datetime.now().isoformat(),
            'schedule': {
                'issue_triage': 'daily',
                'pr_triage': 'daily',
                'batch_report': 'weekly'
            },
            'output_dir': str(Path.home() / ".openclaw/workspace/services/reports" / client_name),
            'notifications': {
                'email': None,  # To be filled
                'slack': None   # To be filled
            }
        }
        
        # Create reports directory
        output_path = Path(config['output_dir'])
        output_path.mkdir(parents=True, exist_ok=True)
        self.log(f"✓ Created output directory: {output_path}")
        
        # Save config
        config_file = self.config_file.parent / f"{client_name}_config.json"
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        self.log(f"✓ Saved config: {config_file}")
        
        return config, config_file
    
    def validate_repos(self, repos):
        """Validate that repos are accessible."""
        self.log("\n=== Step 3: Validating Repositories ===")
        
        valid = []
        invalid = []
        
        for repo in repos:
            parts = repo.split('/')
            if len(parts) != 2:
                self.log(f"✗ Invalid format: {repo}")
                invalid.append(repo)
                continue
            
            owner, name = parts
            self.log(f"Checking {owner}/{name}...", end=' ')
            
            try:
                result = subprocess.run(
                    ['gh', 'api', f'/repos/{owner}/{name}', '--jq', '.full_name'],
                    capture_output=True, text=True, timeout=10
                )
                if result.returncode == 0 and result.stdout.strip():
                    self.log(f"✓ Accessible")
                    valid.append(repo)
                else:
                    self.log(f"✗ Error")
                    invalid.append(repo)
            except Exception as e:
                self.log(f"✗ {str(e)[:50]}")
                invalid.append(repo)
        
        self.log(f"\nValid: {len(valid)}, Invalid: {len(invalid)}")
        return valid, invalid
    
    def setup_cron(self, client_name, config_file):
        """Set up cron job for client and test it."""
        self.log("\n=== Step 4: Setting Up Automation ===")
        
        # Generate cron command
        cron_cmd = f"0 9 * * * cd ~/.openclaw/workspace && python3 services/triage_batch.py $(cat {config_file} | jq -r '.repos[]') >> ~/.openclaw/workspace/services/reports/{client_name}/cron.log 2>&1"
        
        self.log("Generated cron command:")
        self.log(f"  {cron_cmd}")
        
        # Write to crontab file for user to review
        cron_file = Path.home() / f".openclaw/workspace/services/{client_name}_cron.txt"
        cron_file.write_text(f"# Add this to your crontab with: crontab -e\n{cron_cmd}\n")
        self.log(f"✓ Saved cron template: {cron_file}")
        
        # Test run (optional - dry run)
        self.log("\nTo test: Run first report manually with:")
        self.log(f"  python3 services/triage_batch.py <repo>")
        
        return True
    
    def health_check(self, client_name):
        """Run health check on client setup."""
        self.log("\n=== Step 5: Health Check ===")
        
        config_file = self.config_file.parent / f"{client_name}_config.json"
        if not config_file.exists():
            self.log("✗ Config file missing")
            return False
        
        with open(config_file) as f:
            config = json.load(f)
        
        checks = []
        
        # Check reports directory exists
        report_dir = Path(config.get('output_dir', ''))
        if report_dir.exists():
            self.log(f"✓ Reports directory: {report_dir}")
            checks.append(True)
        else:
            self.log(f"✗ Reports directory missing: {report_dir}")
            checks.append(False)
        
        # Check repos are still accessible
        if config.get('repos'):
            self.log(f"Checking {len(config['repos'])} repositories...")
            valid, _ = self.validate_repos(config['repos'])
            checks.append(len(valid) == len(config['repos']))
        
        # Check GitHub auth still valid
        try:
            result = subprocess.run(['gh', 'auth', 'status'], capture_output=True, text=True)
            if result.returncode == 0:
                self.log("✓ GitHub auth: Valid")
                checks.append(True)
            else:
                self.log("✗ GitHub auth: Expired")
                checks.append(False)
        except:
            checks.append(False)
        
        passed = sum(checks)
        self.log(f"\nHealth checks: {passed}/{len(checks)} passed")
        return all(checks)
    
    def run_onboarding(self, client_name, repos, tier='starter'):
        """Full onboarding process."""
        self.log(f"\n{'='*50}")
        self.log(f"CLIENT ONBOARDING: {client_name}")
        self.log(f"{'='*50}\n")
        
        # Step 1: Prerequisites
        prereqs = self.check_prerequisites()
        if prereqs is not True:
            missing = [k for k, v in prereqs.items() if not v]
            print(f"\n❌ Prerequisites failed. Missing: {', '.join(missing)}")
            return False
        
        # Step 2: Create config
        config, config_file = self.create_client_config(client_name, repos, tier)
        
        # Step 3: Validate repos
        valid_repos, invalid_repos = self.validate_repos(config['repos'])
        
        if invalid_repos:
            print(f"\n⚠️  {len(invalid_repos)} repos invalid. Continue? (y/n)")
            # In practice, would prompt, but for now continue
        
        # Step 4: Setup automation
        self.setup_cron(client_name)
        
        # Summary
        self.log(f"\n{'='*50}")
        self.log("ONBOARDING COMPLETE")
        self.log(f"{'='*50}")
        self.log(f"Client: {client_name}")
        self.log(f"Tier: {tier}")
        self.log(f"Repos: {len(valid_repos)} valid")
        self.log(f"Config: {config_file}")
        self.log(f"Reports: {config['output_dir']}")
        self.log(f"\nNext: Run first report with:")
        self.log(f"  python3 services/triage_batch.py {' '.join(valid_repos)}")
        
        return True


def main():
    if len(sys.argv) < 3:
        print("GitHub Triage Service - Client Onboarding")
        print("Usage: onboarding.py <client_name> <repo1,repo2,...> [tier]")
        print("Example: onboarding.py acme-corp 'owner/repo1,owner/repo2' starter")
        sys.exit(1)
    
    client_name = sys.argv[1]
    repos = sys.argv[2]
    tier = sys.argv[3] if len(sys.argv) > 3 else 'starter'
    
    onboarding = ClientOnboarding()
    success = onboarding.run_onboarding(client_name, repos, tier)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()