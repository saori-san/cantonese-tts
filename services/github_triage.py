#!/usr/bin/env python3
"""
GitHub Issue Triage Assistant
A service that automatically fetches, categorizes, and summarizes GitHub issues.
Potential income: $30-50/hr for GitHub project maintenance
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

class GitHubTriage:
    def __init__(self, token: Optional[str] = None):
        self.token = token or os.environ.get("GITHUB_TOKEN")
        self.cache_dir = Path.home() / ".openclaw" / "workspace" / "services" / "cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def fetch_issues(self, owner: str, repo: str, state: str = "open", 
                     labels: Optional[List[str]] = None, limit: int = 30) -> List[Dict]:
        """Fetch issues from GitHub API."""
        # Build query parameters
        params = []
        if state:
            params.extend(["state", state])
        if labels:
            params.extend(["labels", ",".join(labels)])
        if limit:
            params.extend(["per_page", str(min(limit, 100))])
        
        # Build URL with query string
        url = f"/repos/{owner}/{repo}/issues"
        if params:
            # gh api supports -q for query params
            query_parts = [f"{params[i]}={params[i+1]}" for i in range(0, len(params), 2)]
            url += "?" + "&".join(query_parts)
        
        cmd = ["gh", "api", url, "-X", "GET"]
        
        cmd.extend(["--jq", ".[] | {number: .number, title: .title, state: .state, labels: [.labels[].name], created_at: .created_at, author: .user.login, body: .body[0:500]}"])
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode != 0:
                print(f"Error fetching issues: {result.stderr}")
                return []
            
            issues = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    try:
                        issues.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
            return issues
        except subprocess.TimeoutExpired:
            print("Timeout fetching issues")
            return []
        except Exception as e:
            print(f"Error: {e}")
            return []
    
    def categorize_issue(self, title: str, body: str = "", labels: List[str] = None) -> str:
        """Categorize issue based on content."""
        labels = labels or []
        title_lower = title.lower()
        body_lower = (body or "").lower()
        combined = title_lower + " " + body_lower
        
        # Check existing labels first
        bug_labels = ['bug', 'error', 'crash', 'broken', 'fix']
        feature_labels = ['enhancement', 'feature', 'request', 'add']
        doc_labels = ['documentation', 'docs']
        
        for label in labels:
            if any(bl in label.lower() for bl in bug_labels):
                return "bug"
            if any(fl in label.lower() for fl in feature_labels):
                return "feature"
            if any(dl in label.lower() for dl in doc_labels):
                return "docs"
        
        # Heuristic categorization
        if any(word in combined for word in ['bug', 'error', 'crash', 'broken', 'fail', 'not working', "doesn't work", 'issue']):
            return "bug"
        if any(word in combined for word in ['feature', 'add', 'support', 'implement', 'request', 'would be nice', 'enhancement']):
            return "feature"
        if any(word in combined for word in ['doc', 'documentation', 'readme', 'explain', 'example']):
            return "docs"
        if any(word in combined for word in ['question', 'how to', 'help', 'confused', "can't figure out"]):
            return "question"
        
        return "other"
    
    def generate_report(self, owner: str, repo: str, issues: List[Dict]) -> str:
        """Generate a triage report."""
        if not issues:
            return f"No open issues found for {owner}/{repo}"
        
        categories = {"bug": [], "feature": [], "docs": [], "question": [], "other": []}
        for issue in issues:
            cat = self.categorize_issue(
                issue.get("title", ""),
                issue.get("body", ""),
                issue.get("labels", [])
            )
            categories[cat].append(issue)
        
        report = [f"# GitHub Issue Triage Report: {owner}/{repo}"]
        report.append(f"Generated: {datetime.now().isoformat()}")
        report.append(f"Total Issues: {len(issues)}")
        report.append("")
        
        # Priority score calculation
        for cat, cat_issues in categories.items():
            if cat_issues:
                report.append(f"## {cat.upper()} ({len(cat_issues)})")
                # Sort by priority (bugs first, newer first)
                sorted_issues = sorted(cat_issues, 
                    key=lambda x: x.get('created_at', ''), 
                    reverse=True)
                for issue in sorted_issues[:10]:
                    priority = self._calc_priority(issue, cat)
                    report.append(f"- [#{issue['number']}] **{priority}**: {issue['title'][:80]} (by {issue.get('author', 'unknown')})")
                if len(cat_issues) > 10:
                    report.append(f"- ... and {len(cat_issues) - 10} more")
                report.append("")
        
        return "\n".join(report)
    
    def _calc_priority(self, issue: Dict, category: str) -> str:
        """Calculate issue priority based on category and age."""
        # Category-based base priority
        cat_priority = {"bug": "P0", "feature": "P2", "docs": "P3", "question": "P1", "other": "P2"}
        base = cat_priority.get(category, "P2")
        
        # Age bonus (older = higher priority)
        try:
            created = datetime.fromisoformat(issue.get('created_at', '').replace('Z', '+00:00'))
            age_days = (datetime.now(created.tzinfo) - created).days if created.tzinfo else 0
            if age_days > 30:
                return "P0"  # Very old issues escalate
            elif age_days > 7:
                return str(int(base[1]) - 1) if base != "P0" else "P0"
        except:
            pass
        
        return base
    
    def save_report(self, owner: str, repo: str, report: str) -> Path:
        """Save report to cache."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{owner}_{repo}_triage_{timestamp}.md"
        path = self.cache_dir / filename
        path.write_text(report)
        return path

def main():
    if len(sys.argv) < 3:
        print("Usage: github_triage.py <owner> <repo> [limit]")
        print("Example: github_triage.py facebook react 50")
        sys.exit(1)
    
    owner, repo = sys.argv[1], sys.argv[2]
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    
    print(f"Fetching issues from {owner}/{repo}...")
    
    triage = GitHubTriage()
    issues = triage.fetch_issues(owner, repo, limit=limit)
    
    if not issues:
        print("No issues found or error occurred")
        sys.exit(1)
    
    report = triage.generate_report(owner, repo, issues)
    report_path = triage.save_report(owner, repo, report)
    
    print(report)
    print(f"\nReport saved to: {report_path}")

if __name__ == "__main__":
    main()
