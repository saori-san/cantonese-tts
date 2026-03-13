#!/usr/bin/env python3
"""
Example usage of Skill Template.

This file demonstrates how to use the skill in your code.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from main import SkillTemplate, SkillConfig

def basic_usage():
    """Basic usage example."""
    print("=" * 60)
    print("Basic Usage Example")
    print("=" * 60)
    
    # Create skill with default config
    skill = SkillTemplate()
    
    # Execute
    result = skill.execute()
    
    # Print formatted output
    print(skill.format_output(result))
    print()

def custom_config():
    """Custom configuration example."""
    print("=" * 60)
    print("Custom Config Example")
    print("=" * 60)
    
    # Create custom config
    config = SkillConfig(
        debug=True,
        timeout=60,
        output_format="markdown",
        max_results=5
    )
    
    # Create skill with custom config
    skill = SkillTemplate(config)
    
    # Execute
    result = skill.execute()
    
    # Print formatted output
    print(skill.format_output(result))
    print()

def with_parameters():
    """Example with custom parameters."""
    print("=" * 60)
    print("With Parameters Example")
    print("=" * 60)
    
    skill = SkillTemplate()
    
    # Execute with custom parameters
    result = skill.execute(
        query="sample query",
        limit=10,
        filters={"type": "example"}
    )
    
    print(skill.format_output(result))
    print()

def text_output():
    """Example with text output format."""
    print("=" * 60)
    print("Text Output Example")
    print("=" * 60)
    
    config = SkillConfig(output_format="text")
    skill = SkillTemplate(config)
    
    result = skill.execute()
    print(skill.format_output(result))
    print()

if __name__ == "__main__":
    basic_usage()
    custom_config()
    with_parameters()
    text_output()
    
    print("✅ All examples completed!")