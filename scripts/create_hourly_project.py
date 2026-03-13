#!/usr/bin/env python3
"""Create a new hourly project with proper structure."""
import os
import sys
import argparse
from datetime import datetime
from pathlib import Path

# Directions in rotation
DIRECTIONS = ["更聰明", "更多技能", "信頼", "謀生"]

def get_next_direction(last_direction: str = None) -> str:
    """Get next direction in rotation."""
    if not last_direction:
        return DIRECTIONS[0]
    try:
        idx = DIRECTIONS.index(last_direction)
        return DIRECTIONS[(idx + 1) % len(DIRECTIONS)]
    except ValueError:
        return DIRECTIONS[0]

def create_project(name: str, direction: str = None, hour: int = None):
    """Create project structure."""
    workspace = Path(os.environ.get('OPENCLAW_WORKSPACE', 
                   Path.home() / '.openclaw' / 'workspace'))
    
    # Determine hour number
    if hour is None:
        # Auto-detect from memory files
        memory_dir = workspace / 'memory'
        existing = list(memory_dir.glob('2026-03-*.md')) if memory_dir.exists() else []
        hour = 55 + len(existing)  # Rough estimate
    
    # Determine direction
    if direction is None:
        direction = "更多技能"  # Default
    
    # Create project directory
    project_dir = workspace / 'projects' / name.lower().replace(' ', '_')
    project_dir.mkdir(parents=True, exist_ok=True)
    
    # Create structure
    (project_dir / 'src').mkdir(exist_ok=True)
    (project_dir / 'tests').mkdir(exist_ok=True)
    (project_dir / 'docs').mkdir(exist_ok=True)
    
    # README.md
    readme = f"""# {name}

Hour {hour} project - {direction}

## What

[Brief description of what this project does]

## Files

- `src/` - Source code
- `tests/` - Test files  
- `docs/` - Documentation

## Usage

```bash
# Run the main script
python3 src/main.py

# Run tests
python -m pytest tests/
```

## Evidence

[What I built/learned and how it helps]

---
Created: {datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M')} UTC
Direction: {direction}
"""
    
    (project_dir / 'README.md').write_text(readme)
    
    # main.py template
    main_py = f'''#!/usr/bin/env python3
"""
Hour {hour} - {direction}
What: [One sentence description]
"""


def main():
    print(f"Hour {hour}: {direction}")
    # Your code here
    pass


if __name__ == "__main__":
    main()
'''
    
    (project_dir / 'src' / 'main.py').write_text(main_py)
    (project_dir / 'src' / '__init__.py').touch()
    
    # Empty test file
    test_py = f'''#!/usr/bin/env python3
"""Tests for Hour {hour} project."""


def test_placeholder():
    """Example test."""
    assert True
'''
    
    (project_dir / 'tests' / 'test_main.py').write_text(test_py)
    (project_dir / 'tests' / '__init__.py').touch()
    
    # Memory snippet
    time_str = datetime.now(datetime.timezone.utc).strftime('%H:%M')
    memory_snippet = f"""## Hour {hour} ({time_str} UTC) - {direction}

**What**: [Brief description]

**What I Did**:
- [ ] Step 1
- [ ] Step 2  
- [ ] Step 3

**Evidence**:
- File: `projects/{name.lower().replace(' ', '_')}/`
- Tested: ✅/❌

**How This Helps**:
[Why this matters]

---
"""
    
    print(f"✅ Created Hour {hour} project: {name}")
    print(f"   Direction: {direction}")
    print(f"   Location: {project_dir}")
    print(f"\nNext steps:")
    print(f"1. cd {project_dir}")
    print(f"2. Edit README.md with project details")
    print(f"3. Implement in src/main.py")
    print(f"4. Add memory snippet to memory/YYYY-MM-DD.md")
    print(f"\n--- Memory Snippet ---")
    print(memory_snippet)


def main():
    parser = argparse.ArgumentParser(description='Create hourly project structure')
    parser.add_argument('name', help='Project name')
    parser.add_argument('--direction', choices=DIRECTIONS, help='Direction (optional)')
    parser.add_argument('--hour', type=int, help='Hour number (optional)')
    
    args = parser.parse_args()
    create_project(args.name, args.direction, args.hour)


if __name__ == "__main__":
    main()
