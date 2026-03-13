#!/usr/bin/env python3
"""Unit tests for Skill Template."""

import sys
import pytest
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from main import SkillTemplate, SkillConfig, main

class TestSkillConfig:
    """Test SkillConfig dataclass."""
    
    def test_default_values(self):
        """Test default configuration values."""
        config = SkillConfig()
        assert config.debug is False
        assert config.timeout == 30
        assert config.retry_attempts == 3
        assert config.output_format == "json"
        assert config.max_results == 10
    
    def test_custom_values(self):
        """Test custom configuration values."""
        config = SkillConfig(debug=True, timeout=60, max_results=50)
        assert config.debug is True
        assert config.timeout == 60
        assert config.max_results == 50

class TestSkillTemplate:
    """Test SkillTemplate class."""
    
    def test_initialization(self):
        """Test skill initialization."""
        skill = SkillTemplate()
        assert skill.config is not None
        assert skill.results == []
    
    def test_validate_input_default(self):
        """Test default input validation."""
        skill = SkillTemplate()
        assert skill.validate_input() is True
        assert skill.validate_input(any_param="value") is True
    
    def test_execute_success(self):
        """Test successful execution."""
        skill = SkillTemplate()
        result = skill.execute()
        
        assert result["success"] is True
        assert "results" in result
        assert "metadata" in result
        assert len(result["results"]) > 0
    
    def test_format_output_json(self):
        """Test JSON output formatting."""
        skill = SkillTemplate()
        data = {"key": "value", "number": 42}
        output = skill.format_output(data)
        
        assert '"key": "value"' in output
        assert '"number": 42' in output
    
    def test_format_output_text(self):
        """Test text output formatting."""
        config = SkillConfig(output_format="text")
        skill = SkillTemplate(config)
        data = {"key": "value", "number": 42}
        output = skill.format_output(data)
        
        assert "key: value" in output
        assert "number: 42" in output
    
    def test_format_output_markdown(self):
        """Test markdown output formatting."""
        config = SkillConfig(output_format="markdown")
        skill = SkillTemplate(config)
        data = {"key": "value"}
        output = skill.format_output(data)
        
        assert "# Results" in output
        assert "**key**" in output

class TestMain:
    """Test main function."""
    
    def test_main_with_no_args(self):
        """Test main with no arguments."""
        # Should run successfully with defaults
        sys.argv = ["main.py"]
        result = main()
        assert result == 0

if __name__ == "__main__":
    pytest.main([__file__, "-v"])