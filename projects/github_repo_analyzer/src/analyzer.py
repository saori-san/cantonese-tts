#!/usr/bin/env python3
"""GitHub Repository Analyzer - Clone and analyze any public repo."""
import os
import sys
import json
import subprocess
import tempfile
from pathlib import Path
from collections import Counter
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class RepoStats:
    """Repository statistics."""
    name: str
    url: str
    total_files: int
    total_lines: int
    languages: dict
    file_types: dict
    largest_files: list
    recent_commits: int
    readme_length: int
    has_tests: bool
    has_ci: bool
    license_type: Optional[str]


def clone_repo(repo_url: str, temp_dir: Path) -> Path:
    """Clone repository to temp directory."""
    repo_name = repo_url.split('/')[-1].replace('.git', '')
    target = temp_dir / repo_name
    
    print(f"Cloning {repo_url}...")
    result = subprocess.run(
        ['git', 'clone', '--depth', '50', repo_url, str(target)],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        raise Exception(f"Clone failed: {result.stderr}")
    
    return target


def count_lines(filepath: Path) -> int:
    """Count lines in a file."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return len(f.readlines())
    except:
        return 0


def detect_language(filepath: Path) -> Optional[str]:
    """Detect programming language from extension."""
    ext_map = {
        '.py': 'Python', '.js': 'JavaScript', '.ts': 'TypeScript',
        '.go': 'Go', '.rs': 'Rust', '.java': 'Java',
        '.cpp': 'C++', '.c': 'C', '.rb': 'Ruby',
        '.php': 'PHP', '.swift': 'Swift', '.kt': 'Kotlin',
        '.sh': 'Shell', '.sql': 'SQL', '.html': 'HTML',
        '.css': 'CSS', '.md': 'Markdown', '.json': 'JSON',
        '.yaml': 'YAML', '.yml': 'YAML', '.toml': 'TOML',
    }
    
    ext = filepath.suffix.lower()
    if ext in ext_map:
        return ext_map[ext]
    
    name = filepath.name.lower()
    if name == 'dockerfile':
        return 'Dockerfile'
    if name == 'makefile':
        return 'Makefile'
    
    return None


def analyze_repo(repo_path: Path, repo_url: str = "") -> RepoStats:
    """Analyze repository structure."""
    print(f"Analyzing {repo_path.name}...")
    
    total_files = 0
    total_lines = 0
    language_lines = Counter()
    file_types = Counter()
    file_sizes = []
    
    skip_ext = {'.png', '.jpg', '.jpeg', '.gif', '.zip', '.tar', '.gz'}
    skip_dirs = {'.git', 'node_modules', '__pycache__', 'venv', 'dist', 'build'}
    
    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        
        for file in files:
            filepath = Path(root) / file
            ext = filepath.suffix.lower()
            
            if ext in skip_ext:
                continue
            
            total_files += 1
            lines = count_lines(filepath)
            total_lines += lines
            
            file_types[ext if ext else 'none'] += 1
            
            lang = detect_language(filepath)
            if lang:
                language_lines[lang] += lines
            
            file_sizes.append((str(filepath.relative_to(repo_path)), lines))
    
    largest_files = sorted(file_sizes, key=lambda x: x[1], reverse=True)[:10]
    
    total_lang_lines = sum(language_lines.values())
    languages = {}
    for lang, lines in language_lines.most_common():
        languages[lang] = {
            'lines': lines,
            'percentage': round(lines / total_lang_lines * 100, 1) if total_lang_lines else 0
        }
    
    has_tests = (repo_path / 'tests').exists() or (repo_path / 'test').exists()
    has_ci = (repo_path / '.github' / 'workflows').exists()
    
    license_type = None
    for lf in ['LICENSE', 'LICENSE.md']:
        if (repo_path / lf).exists():
            license_type = lf
            break
    
    readme_length = 0
    for rf in ['README.md', 'README.rst']:
        if (repo_path / rf).exists():
            readme_length = count_lines(repo_path / rf)
            break
    
    try:
        result = subprocess.run(
            ['git', '-C', str(repo_path), 'log', '--oneline', '--since=30.days'],
            capture_output=True, text=True
        )
        recent_commits = len([l for l in result.stdout.split('\n') if l.strip()])
    except:
        recent_commits = 0
    
    return RepoStats(
        name=repo_path.name,
        url="",
        total_files=total_files,
        total_lines=total_lines,
        languages=languages,
        file_types=dict(file_types.most_common(10)),
        largest_files=[{"file": f[0], "lines": f[1]} for f in largest_files],
        recent_commits=recent_commits,
        readme_length=readme_length,
        has_tests=has_tests,
        has_ci=has_ci,
        license_type=license_type
    )


def main():
    if len(sys.argv) < 2:
        print("Usage: analyzer.py <repo-url>")
        print("Example: analyzer.py https://github.com/user/repo")
        sys.exit(1)
    
    repo_url = sys.argv[1]
    
    with tempfile.TemporaryDirectory() as tmp:
        try:
            repo_path = clone_repo(repo_url, Path(tmp))
            stats = analyze_repo(repo_path, repo_url)
            
            print(f"\n{'='*60}")
            print(f"Repository: {stats.name}")
            print(f"{'='*60}")
            print(f"Total Files: {stats.total_files:,}")
            print(f"Total Lines: {stats.total_lines:,}")
            print(f"Recent Commits (30d): {stats.recent_commits}")
            print(f"\nLanguages:")
            for lang, data in sorted(stats.languages.items(), key=lambda x: x[1]['lines'], reverse=True)[:6]:
                bar = '█' * int(data['percentage'] / 5)
                print(f"  {lang:12} {data['lines']:>8,} ({data['percentage']:>5.1f}%) {bar}")
            
            print(f"\nQuality Indicators:")
            print(f"  Tests: {'✅' if stats.has_tests else '❌'}")
            print(f"  CI/CD: {'✅' if stats.has_ci else '❌'}")
            print(f"  License: {'✅' if stats.license_type else '❌'}")
            
            # Save JSON
            output = Path.cwd() / f"{stats.name}_analysis.json"
            with open(output, 'w') as f:
                json.dump(asdict(stats), f, indent=2)
            print(f"\nSaved: {output}")
            
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()
