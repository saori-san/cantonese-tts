#!/usr/bin/env python3
"""
GitHub Issue + PR Triage Assistant v2
A service that automatically fetches, categorizes, and summarizes GitHub issues and PRs.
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
        query = f"per_page={min(limit, 100)}"
        if state:
            query += f"&state={state}"
        if labels:
            query += f"&labels={','.join(labels)}"
        
        url = f"/repos/{owner}/{repo}/issues?{query}"
        cmd = ["gh", "api", url, "-X", "GET"]
        cmd.extend(["--jq", ".[] | {number: .number, title: .title, state: .state, labels: [.labels[].name], created_at: .created_at, author: .user.login, body: .body[0:500]}"])
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode != 0:
                print(f"Error fetching issues: {result.stderr}")
                return []
            issues = [json.loads(line) for line in result.stdout.strip().split('\n') if line and line.strip()]
            return issues
        except Exception as e:
            print(f"Error: {e}")
            return []
    
    def fetch_pulls(self, owner: str, repo: str, state: str = "open", limit: int = 30) -> List[Dict]:
        """Fetch pull requests from GitHub API."""
        query = f"per_page={min(limit, 100)}"
        if state:
            query += f"&state={state}"
        
        url = f"/repos/{owner}/{repo}/pulls?{query}"
        cmd = ["gh", "api", url, "-X", "GET"]
        cmd.extend(["--jq", ".[] | {number: .number, title: .title, state: .state, draft: .draft, author: .user.login, created_at: .created_at, updated_at: .updated_at, head: .head.ref, base: .base.ref}"])
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode != 0:
                print(f"Error fetching PRs: {result.stderr}")
                return []
            prs = [json.loads(line) for line in result.stdout.strip().split('\n') if line and line.strip()]
            return prs
        except Exception as e:
            print(f"Error: {e}")
            return []
    
    def categorize_issue(self, title: str, body: str = "", labels: List[str] = None) -> str:
        """Categorize issue based on content."""
        labels = labels or []
        title_lower = title.lower()
        body_lower = (body or "").lower()
        combined = title_lower + " " + body_lower
        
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
        
        if any(word in combined for word in ['bug', 'error', 'crash', 'broken', 'fail', 'not working']):
            return "bug"
        if any(word in combined for word in ['feature', 'add', 'support', 'implement', 'request']):
            return "feature"
        if any(word in combined for word in ['doc', 'documentation', 'readme', 'explain']):
            return "docs"
        if any(word in combined for word in ['question', 'how to', 'help', 'confused']):
            return "question"
        return "other"
    
    def categorize_pr(self, title: str, draft: bool) -> str:
        """Categorize PR based on content and status."""
        if draft:
            return "draft"
        title_lower = title.lower()
        if any(word in title_lower for word in ['fix', 'bug', 'hotfix', 'patch']):
            return "fix"
        if any(word in title_lower for word in ['feature', 'add', 'implement', 'support']):
            return "feature"
        if any(word in title_lower for word in ['docs', 'readme', 'documentation', 'example']):
            return "docs"
        if any(word in title_lower for word in ['refactor', 'cleanup', 'optimize']):
            return "refactor"
        if any(word in title_lower for word in ['test', 'spec']):
            return "test"
        return "other"
    
    def _calc_priority(self, issue: Dict, category: str) -> str:
        """Calculate issue priority."""
        cat_priority = {"bug": "P0", "feature": "P2", "docs": "P3", "question": "P1", "other": "P2"}
        base = cat_priority.get(category, "P2")
        try:
            created = datetime.fromisoformat(issue.get('created_at', '').replace('Z', '+00:00'))
            age_days = (datetime.now(created.tzinfo) - created).days
            if age_days > 30:
                return "P0"
            elif age_days > 7:
                return str(int(base[1]) - 1) if base != "P0" else "P0"
        except:
            pass
        return base
    
    def _days_old(self, iso_time: str) -> int:
        """Calculate days since ISO timestamp."""
        try:
            dt = datetime.fromisoformat(iso_time.replace('Z', '+00:00'))
            return (datetime.now(dt.tzinfo) - dt).days
        except:
            return 0
    
    def generate_report(self, owner: str, repo: str, issues: List[Dict]) -> str:
        """Generate an issue triage report."""
        if not issues:
            return f"No open issues found for {owner}/{repo}"
        
        categories = {"bug": [], "feature": [], "docs": [], "question": [], "other": []}
        for issue in issues:
            cat = self.categorize_issue(issue.get("title", ""), issue.get("body", ""), issue.get("labels", []))
            categories[cat].append(issue)
        
        report = [f"# GitHub Issue Triage Report: {owner}/{repo}"]
        report.append(f"Generated: {datetime.now().isoformat()}")
        report.append(f"Total Issues: {len(issues)}")
        report.append("")
        
        for cat, cat_issues in categories.items():
            if cat_issues:
                report.append(f"## {cat.upper()} ({len(cat_issues)})")
                sorted_issues = sorted(cat_issues, key=lambda x: x.get('created_at', ''), reverse=True)
                for issue in sorted_issues[:10]:
                    priority = self._calc_priority(issue, cat)
                    report.append(f"- [#{issue['number']}] **{priority}**: {issue['title'][:80]} (by {issue.get('author', 'unknown')})")
                if len(cat_issues) > 10:
                    report.append(f"- ... and {len(cat_issues) - 10} more")
                report.append("")
        
        return "\n".join(report)
    
    def generate_pr_report(self, owner: str, repo: str, prs: List[Dict]) -> str:
        """Generate a PR triage report."""
        if not prs:
            return f"No open PRs found for {owner}/{repo}"
        
        categories = {"fix": [], "feature": [], "docs": [], "refactor": [], "test": [], "draft": [], "