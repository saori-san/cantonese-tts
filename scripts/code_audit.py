#!/usr/bin/env python3
"""
Code Audit Tool - Automated code quality checks
Direction: 信賴 (Reliable) - Review code for bugs and issues
"""

import ast
import os
import sys
from pathlib import Path
from typing import List, Dict, Any

class CodeAuditor:
    """Audits Python code for common issues"""
    
    def __init__(self, path: str = "scripts"):
        self.target_path = Path(path)
        self.issues: List[Dict[str, Any]] = []
        self.stats = {
            "files_checked": 0,
            "lines_of_code": 0,
            "issues_found": 0,
            "categories": {}
        }
    
    def audit_file(self, filepath: Path) -> List[Dict]:
        """Audit a single Python file"""
        file_issues = []
        
        try:
            source = filepath.read_text()
            self.stats["lines_of_code"] += len(source.splitlines())
            
            # Syntax check
            try:
                tree = ast.parse(source)
            except SyntaxError as e:
                file_issues.append({
                    "file": str(filepath),
                    "line": e.lineno,
                    "type": "SYNTAX_ERROR",
                    "message": str(e)
                })
                return file_issues
            
            # Check for common patterns
            for node in ast.walk(tree):
                # Check for bare except
                if isinstance(node, ast.ExceptHandler):
                    if node.type is None:
                        file_issues.append({
                            "file": str(filepath),
                            "line": node.lineno,
                            "type": "BARE_EXCEPT",
                            "message": "Bare 'except:' clause - use 'except Exception:'"
                        })
                
                # Check for print in functions (might be debug code)
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id == "print":
                        # Get parent function name
                        file_issues.append({
                            "file": str(filepath),
                            "line": node.lineno,
                            "type": "PRINT_STATEMENT",
                            "message": "Print statement found - consider using logging"
                        })
                
                # Check for mutable default arguments
                if isinstance(node, ast.FunctionDef):
                    for default in node.args.defaults:
                        if isinstance(default, (ast.List, ast.Dict)):
                            file_issues.append({
                                "file": str(filepath),
                                "line": node.lineno,
                                "type": "MUTABLE_DEFAULT",
                                "message": f"Mutable default argument in '{node.name}'"
                            })
            
            # Check file-level patterns
            if "TODO" in source.upper():
                for i, line in enumerate(source.splitlines(), 1):
                    if "TODO" in line.upper():
                        file_issues.append({
                            "file": str(filepath),
                            "line": i,
                            "type": "TODO_COMMENT",
                            "message": f"TODO found: {line.strip()[:50]}"
                        })
            
        except Exception as e:
            file_issues.append({
                "file": str(filepath),
                "line": 0,
                "type": "READ_ERROR",
                "message": str(e)
            })
        
        return file_issues
    
    def audit_all(self):
        """Audit all Python files in target directory"""
        if not self.target_path.exists():
            print(f"❌ Path not found: {self.target_path}")
            return
        
        py_files = list(self.target_path.glob("*.py"))
        self.stats["files_checked"] = len(py_files)
        
        print(f"🔍 Auditing {len(py_files)} Python files...")
        print("=" * 50)
        
        for filepath in sorted(py_files):
            file_issues = self.audit_file(filepath)
            self.issues.extend(file_issues)
            
            if file_issues:
                print(f"\n📄 {filepath.name}")
                for issue in file_issues:
                    print(f"   Line {issue['line']}: [{issue['type']}] {issue['message'][:60]}")
        
        self.stats["issues_found"] = len(self.issues)
        
        # Categorize issues
        for issue in self.issues:
            cat = issue["type"]
            self.stats["categories"][cat] = self.stats["categories"].get(cat, 0) + 1
    
    def generate_report(self) -> Dict:
        """Generate audit report"""
        return {
            "summary": {
                "files_checked": self.stats["files_checked"],
                "lines_of_code": self.stats["lines_of_code"],
                "total_issues": self.stats["issues_found"],
                "issues_per_100_lines": round(
                    self.stats["issues_found"] / max(self.stats["lines_of_code"], 1) * 100, 2
                )
            },
            "categories": self.stats["categories"],
            "issues": self.issues[:20],  # Top 20 issues
            "recommendations": self._get_recommendations()
        }
    
    def _get_recommendations(self) -> List[str]:
        """Generate recommendations based on findings"""
        recs = []
        
        if self.stats["categories"].get("TODO_COMMENT", 0) > 5:
            recs.append("Address TODO comments - consider creating issues/tasks")
        
        if self.stats["categories"].get("PRINT_STATEMENT", 0) > 10:
            recs.append("Replace print statements with proper logging")
        
        if self.stats["categories"].get("BARE_EXCEPT", 0) > 0:
            recs.append("Fix bare except clauses - use specific exception types")
        
        if not recs:
            recs.append("Code quality is good! Keep up the standards.")
        
        return recs


def main():
    """Run code audit"""
    print("🛡️ Code Audit Tool - 信賴 (Reliable)")
    print("=" * 50)
    
    auditor = CodeAuditor("scripts")
    auditor.audit_all()
    
    report = auditor.generate_report()
    
    print(f"\n{'='*50}")
    print("📊 AUDIT SUMMARY")
    print("=" * 50)
    print(f"Files checked:     {report['summary']['files_checked']}")
    print(f"Lines of code:     {report['summary']['lines_of_code']:,}")
    print(f"Total issues:      {report['summary']['total_issues']}")
    
    if report['summary']['issues_per_100_lines'] > 0:
        print(f"Issues per 100 LOC: {report['summary']['issues_per_100_lines']}")
    
    if report['categories']:
        print(f"\n📋 Issue Categories:")
        for cat, count in sorted(report['categories'].items(), key=lambda x: -x[1]):
            print(f"   {cat}: {count}")
    
    print(f"\n💡 Recommendations:")
    for rec in report['recommendations']:
        print(f"   • {rec}")
    
    # Output JSON for automation
    import json
    print(f"\n📤 JSON Output:")
    print(json.dumps(report['summary'], indent=2))
    
    return 0 if report['summary']['total_issues'] < 20 else 1


if __name__ == "__main__":
    sys.exit(main())
