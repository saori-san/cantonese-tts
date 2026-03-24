#!/usr/bin/env python3
"""GitHub Triage Service with Issues + PRs support"""
import os, json, subprocess, sys
from pathlib import Path
from datetime import datetime

class GitHubTriage:
    cache_dir = Path.home() / ".openclaw/workspace/services/cache"
    
    def fetch_issues(self, owner, repo, limit=30):
        query = f"per_page={min(limit, 100)}&state=open"
        cmd = ["gh", "api", f"/repos/{owner}/{repo}/issues?{query}", "-X", "GET",
               "--jq", ".[] | {number: .number, title: .title, created_at: .created_at, author: .user.login}"]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if r.returncode != 0: return []
            return [json.loads(l) for l in r.stdout.strip().split('\n') if l.strip()]
        except: return []
    
    def fetch_pulls(self, owner, repo, limit=20):
        query = f"per_page={min(limit, 100)}&state=open"
        cmd = ["gh", "api", f"/repos/{owner}/{repo}/pulls?{query}", "-X", "GET",
               "--jq", ".[] | {number: .number, title: .title, draft: .draft, author: .user.login, updated_at: .updated_at}"]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if r.returncode != 0: return []
            return [json.loads(l) for l in r.stdout.strip().split('\n') if l.strip()]
        except: return []
    
    def save_report(self, name, content):
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = self.cache_dir / f"{name}_{ts}.md"
        path.write_text(content)
        return path

def main():
    if len(sys.argv) < 3:
        print("Usage: triage_service.py <owner> <repo> [--prs]")
        sys.exit(1)
    
    owner, repo = sys.argv[1], sys.argv[2]
    do_prs = "--prs" in sys.argv
    triage = GitHubTriage()
    
    if do_prs:
        print(f"Fetching PRs from {owner}/{repo}...")
        prs = triage.fetch_pulls(owner, repo)
        if not prs:
            print("No PRs found")
            sys.exit(1)
        
        # Simple categorization
        categories = {"draft": [], "fix": [], "feature": [], "other": []}
        for p in prs:
            if p.get("draft"):
                cat = "draft"
            elif "fix" in p["title"].lower():
                cat = "fix"
            elif "feat" in p["title"].lower():
                cat = "feature"
            else:
                cat = "other"
            categories[cat].append(p)
        
        lines = [f"# PR Report: {owner}/{repo}", f"Total: {len(prs)}", ""]
        for cat, items in categories.items():
            if items:
                lines.append(f"## {cat.upper()}: {len(items)}")
                for p in items[:10]:
                    d = " [DRAFT]" if p.get("draft") else ""
                    lines.append(f"- #{p['number']}: {p['title'][:70]}{d}")
                lines.append("")
        
        report = "\n".join(lines)
    else:
        print(f"Fetching issues from {owner}/{repo}...")
        issues = triage.fetch_issues(owner, repo)
        if not issues:
            print("No issues found")
            sys.exit(1)
        
        bugs = [i for i in issues if "bug" in i["title"].lower() or "fix" in i["title"].lower()]
        feats = [i for i in issues if "feat" in i["title"].lower() or "add" in i["title"].lower()]
        other = [i for i in issues if i not in bugs and i not in feats]
        
        lines = [f"# Issue Report: {owner}/{repo}", f"Total: {len(issues)}", ""]
        if bugs:
            lines.append(f"## BUGS: {len(bugs)}")
            for i in bugs[:8]: lines.append(f"- #{i['number']}: {i['title'][:70]}")
            lines.append("")
        if feats:
            lines.append(f"## FEATURES: {len(feats)}")
            for i in feats[:8]: lines.append(f"- #{i['number']}: {i['title'][:70]}")
            lines.append("")
        if other:
            lines.append(f"## OTHER: {len(other)}")
            for i in other[:5]: lines.append(f"- #{i['number']}: {i['title'][:70]}")
            lines.append("")
        report = "\n".join(lines)
    
    path = triage.save_report(f"{owner}_{repo}", report)
    print(report)
    print(f"\nSaved: {path}")

if __name__ == "__main__":
    main()
