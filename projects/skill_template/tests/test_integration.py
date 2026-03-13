#!/usr/bin/env python3
"""Integration tests for Skill Template.

Tests end-to-end workflows and edge cases.
"""

import sys
import json
import pytest
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from main import SkillTemplate, SkillConfig

class TestSkillTemplateIntegration:
    """Integration tests for complete workflows."""
    
    def test_full_workflow_with_config_file(self):
        """Test loading config from file and executing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.json"
            config_data = {
                "skill_name": "Test Skill",
                "settings": {"debug": True, "timeout": 60},
                "defaults": {"output_format": "json", "max_results": 5}
            }
            with open(config_path, 'w') as f:
                json.dump(config_data, f)
            
            config = SkillConfig.from_json(config_path)
            skill = SkillTemplate(config)
            
            result = skill.execute(test_param="value")
            
            assert result["success"] is True
            assert len(result["results"]) <= 5
            assert result["metadata"]["config"]["debug"] is True
    
    def test_execution_with_invalid_input(self):
        """Test handling of invalid input."""
        class StrictSkill(SkillTemplate):
            def validate_input(self, **kwargs) -> bool:
                if "required" not in kwargs:
                    self.error = "Missing required parameter"
                    return False
                return True
        
        skill = StrictSkill()
        result = skill.execute()  # Missing required param
        
        assert result["success"] is False
        assert "error" in result
    
    def test_multiple_executions_accumulate_results(self):
        """Test that multiple executions accumulate results."""
        skill = SkillTemplate()
        
        skill.execute(data="first")
        skill.execute(data="second")
        skill.execute(data="third")
        
        # Results should accumulate
        assert len(skill.results) == 3
    
    def test_format_output_all_types(self):
        """Test all output format types produce valid output."""
        data = {"key": "value", "number": 42, "list": [1, 2, 3]}
        
        for fmt in ["json", "text", "markdown"]:
            config = SkillConfig(output_format=fmt)
            skill = SkillTemplate(config)
            output = skill.format_output(data)
            
            assert isinstance(output, str)
            assert len(output) > 0
            
            if fmt == "json":
                # Should be valid JSON
                assert json.loads(output)
    
    def test_config_environment_substitution(self):
        """Test that environment variables are substituted in config."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.json"
            config_data = {
                "api_keys": {"test": "${TEST_VAR}"}
            }
            with open(config_path, 'w') as f:
                json.dump(config_data, f)
            
            with patch.dict('os.environ', {'TEST_VAR': 'secret_value'}):
                # Note: Actual env substitution would need implementation
                pass  # Placeholder for env var testing
    
    def test_error_handling_in_execute(self):
        """Test that exceptions in execute are handled gracefully."""
        class FailingSkill(SkillTemplate):
            def execute(self, **kwargs):
                raise ValueError("Simulated error")
        
        skill = FailingSkill()
        
        # Should raise (for now) - in production might want to catch
        with pytest.raises(ValueError):
            skill.execute()
    
    def test_large_result_set_respects_max_results(self):
        """Test that large result sets are limited by config."""
        config = SkillConfig(max_results=3)
        skill = SkillTemplate(config)
        
        # Simulate many results
        for i in range(10):
            skill.results.append({"id": i})
        
        result = skill.execute()
        
        assert len(result["results"]) <= 3

class TestSkillConfigEdgeCases:
    """Edge case tests for configuration."""
    
    def test_from_json_missing_file(self):
        """Test handling of missing config file."""
        with pytest.raises(FileNotFoundError):
            SkillConfig.from_json(Path("/nonexistent/config.json"))
    
    def test_from_json_invalid_json(self):
        """Test handling of invalid JSON."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.json"
            with open(config_path, 'w') as f:
                f.write("not valid json")
            
            with pytest.raises(json.JSONDecodeError):
                SkillConfig.from_json(config_path)
    
    def test_from_json_partial_config(self):
        """Test loading config with partial settings."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = Path(tmpdir) / "config.json"
            config_data = {"settings": {"debug": True}}  # Missing other fields
            with open(config_path, 'w') as f:
                json.dump(config_data, f)
            
            config = SkillConfig.from_json(config_path)
            
            # Should use defaults for missing fields
            assert config.debug is True
            assert config.timeout == 30  # Default

class TestPerformanceAndLimits:
    """Performance and limit tests."""
    
    def test_large_output_formatting(self):
        """Test handling of large data structures."""
        config = SkillConfig(output_format="json")
        skill = SkillTemplate(config)
        
        large_data = {
            "items": [{"id": i, "data": "x" * 100} for i in range(1000)]
        }
        
        output = skill.format_output(large_data)
        
        # Should complete without error
        assert len(output) > 10000
        parsed = json.loads(output)
        assert len(parsed["items"]) == 1000

if __name__ == "__main__":
    pytest.main([__file__, "-v"])