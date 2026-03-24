#!/usr/bin/env python3
"""GitHub Triage Batch Processor - Multi-repo support"""
import subprocess
import json
import sys
import time
from pathlib import Path
from datetime import datetime


def fetch_repo(owner, repo, max_retries=3, retry_delay=2):
    """Fetch basic repo stats with retry logic."""
    url = f"/repos/{owner}/{repo}"
    cmd = ["gh", "api", url, "--jq", ". | {name: .name, stars: .stargazers_count, forks: .forks_count, issues: .open_issues_count, updated: .updated_at}"]
    last_error = None
    
    for attempt in range(1, max_retries + 1):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            if r.returncode == 0:
                return json.loads(r.stdout)
            
            # Handle rate limiting
            if "rate limit" in r.stderr.lower():
                last_error = f"Rate limited (attempt {attempt})"
                time.sleep(retry_delay * attempt)  # Exponential backoff
                continue
            
            last_error = r.stderr[:100]
            
        except subprocess.TimeoutExpired:
            last_error = f"Timeout (attempt {attempt})"
        except Exception as e:
            last_error = str(e)[:100]
        
        if attempt < max_retries:
            time.sleep(retry_delay)
    
    return None


def validate_repo_name(repo_spec):
    """Validate repo name format owner/repo."""
    if not repo_spec or not isinstance(repo_spec, str):
        return False, "Empty or invalid input"
    
    parts = repo_spec.split('/')
    if len(parts) != 2:
        return False, "Format should be 'owner/repo'"
    
    if not all(p.strip() for p in parts):
        return False, "Owner and repo cannot be empty"
    
    # Check for invalid chars
    invalid_chars = [' ', '\t', '\n', '\\', '<', '>', '|', '*', '?']
    for char in invalid_chars:
        if char in repo_spec:
            return False, f"Invalid character: '{char}'"
    
    return True, ""


def batch_triage(repos, output_dir=None):
    """Triage multiple repos and generate summary report."""
    output_dir = Path(output_dir) if output_dir else Path.home() / ".openclaw/workspace/services/cache"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Validate all repo names first
    valid_repos = []
    invalid_count = 0
    for repo_spec in repos:
        is_valid, error = validate_repo_name(repo_spec)
        if is_valid:
            valid_repos.append(repo_spec)
        else:
            print(f"⚠️ SKIP: {repo_spec} - {error}")
            invalid_count += 1
    
    results = []
    errors = []
    print(f"\n📊 Processing {len(valid_repos)} valid repositories...")
    if invalid_count > 0:
        print(f" ({invalid_count} skipped due to invalid format)\n")
    else:
        print()
    
    for repo_spec in valid_repos:
        owner, repo = repo_spec.split('/')
        print(f"📁 {owner}/{repo}...", end=' ', flush=True)
        info = fetch_repo(owner, repo)
        if info:
            print(f"✓ {info['stars']}⭐, {info['issues']} issues")
            results.append({
                'repo': f"{owner}/{repo}",
                'stars': info['stars'],
                'forks': info['forks'],
                'open_issues': info['issues'],
                'last_updated': info['updated'][:10] if info.get('updated') else 'unknown'
            })
        else:
            print("✗ Failed (private/error)")
            errors.append(f"{owner}/{repo}")
    
    # Generate batch report
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = output_dir / f"batch_report_{timestamp}.md"
    
    lines = ["# GitHub Batch Triage Report", f"Generated: {datetime.now().isoformat()}", ""]
    lines.append(f"## Summary: {len(results)} repositories")
    lines.append("")
    
    # Sort by stars
    sorted_results = sorted(results, key=lambda x: x['stars'], reverse=True)
    lines.append("| Repository | Stars | Forks | Open Issues | Updated |")
    lines.append("|------------|-------|-------|-------------|--------|")
    for r in sorted_results:
        lines.append(f"| {r['repo']} | {r['stars']} | {r['forks']} | {r['open_issues']} | {r['last_updated']} |")
    lines.append("")
    lines.append("## Quick Actions")
    for r in sorted_results[:5]:
        lines.append(f"- [ ] Triage {r['repo']} ({r['open_issues']} open issues)")
    
    report_text = "\n".join(lines)
    report_path.write_text(report_text)
    print(f"\n✅ Report saved: {report_path}")
    
    return report_path, results, errors


def main():
    if len(sys.argv) < 2:
        print("GitHub Batch Triage Tool v1.2")
        print("Usage: triage_batch.py <owner/repo> [owner/repo] ...")
        print("Example: triage_batch.py openclaw/openclaw microsoft/vscode")
        print("\nFeatures:")
        print(" ✓ Validates repo names before processing")
        print(" ✓ Retries failed requests (up to 3x)")
        print(" ✓ Sorts results by popularity (stars)")
        print(" ✓ Shows clear error/success summary")
        print(" ✓ Proper import structure (v1.2 fix)")
        sys.exit(1)
    
    repos = sys.argv[1:]
    report_path, results, errors = batch_triage(repos)
    
    # Print summary
    print(f"\n{'='*50}")
    print(f"✅ Batch Triage Complete")
    print(f"{'='*50}")
    print(f"Successful: {len(results)} repos")
    if errors:
        print(f"Failed: {len(errors)} repos ({', '.join(errors[:3])}" + ("...)" if len(errors) > 3 else ")"))
    print(f"Total stars: {sum(r['stars'] for r in results):,}")
    total_issues = sum(r['open_issues'] for r in results)
    print(f"Total issues: {total_issues:,}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()
