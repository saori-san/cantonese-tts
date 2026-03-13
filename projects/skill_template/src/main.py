#!/usr/bin/env python3
"""
Skill Template - Main Implementation

A production-ready template for building OpenClaw skills.
Copy this file and customize for your use case.
"""

import os
import sys
import json
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass

@dataclass
class SkillConfig:
    """Configuration for the skill."""
    debug: bool = False
    timeout: int = 30
    retry_attempts: int = 3
    output_format: str = "json"
    max_results: int = 10
    
    @classmethod
    def from_json(cls, config_path: Path) -> "SkillConfig":
        """Load config from JSON file."""
        with open(config_path) as f:
            data = json.load(f)
        settings = data.get("settings", {})
        defaults = data.get("defaults", {})
        return cls(
            debug=settings.get("debug", False),
            timeout=settings.get("timeout", 30),
            retry_attempts=settings.get("retry_attempts", 3),
            output_format=defaults.get("output_format", "json"),
            max_results=defaults.get("max_results", 10)
        )

class SkillTemplate:
    """
    Main skill class.
    
    Implements the core functionality of your skill.
    Extend this class with your specific logic.
    """
    
    def __init__(self, config: Optional[SkillConfig] = None):
        """Initialize the skill."""
        self.config = config or SkillConfig()
        self.results: list = []
        
    def validate_input(self, **kwargs) -> bool:
        """
        Validate input parameters.
        
        Override this method to add custom validation.
        Returns True if valid, False otherwise.
        """
        return True
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute the main skill logic.
        
        This is where your skill does its work.
        Override this method with your implementation.
        
        Returns:
            Dict containing results and metadata
        """
        if not self.validate_input(**kwargs):
            return {
                "success": False,
                "error": "Invalid input",
                "results": []
            }
        
        # TODO: Implement your skill logic here
        result = {
            "message": "Skill executed successfully",
            "sample_data": "Replace with actual results"
        }
        
        self.results.append(result)
        
        return {
            "success": True,
            "results": self.results[:self.config.max_results],
            "metadata": {
                "count": len(self.results),
                "config": {
                    "debug": self.config.debug,
                    "timeout": self.config.timeout,
                    "retry_attempts": self.config.retry_attempts,
                    "output_format": self.config.output_format,
                    "max_results": self.config.max_results
                }
            }
        }
    
    def format_output(self, data: Dict[str, Any]) -> str:
        """
        Format output based on configured format.
        
        Supports: json, text, markdown
        """
        fmt = self.config.output_format
        
        if fmt == "json":
            return json.dumps(data, indent=2)
        elif fmt == "text":
            lines = []
            for key, value in data.items():
                lines.append(f"{key}: {value}")
            return "\n".join(lines)
        elif fmt == "markdown":
            lines = ["# Results", ""]
            for key, value in data.items():
                lines.append(f"**{key}**: {value}")
            return "\n".join(lines)
        else:
            return str(data)

def main():
    """CLI entry point."""
    # Load config from file if exists
    config_path = Path(__file__).parent.parent / "config.json"
    config = SkillConfig.from_json(config_path) if config_path.exists() else SkillConfig()
    
    # Initialize skill
    skill = SkillTemplate(config)
    
    # Execute with CLI args
    args = sys.argv[1:]
    kwargs = {}
    for arg in args:
        if "=" in arg:
            key, value = arg.split("=", 1)
            kwargs[key] = value
    
    # Run skill
    result = skill.execute(**kwargs)
    
    # Output
    print(skill.format_output(result))
    
    return 0 if result["success"] else 1

if __name__ == "__main__":
    sys.exit(main())