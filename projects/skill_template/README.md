# OpenClaw Skill Template

A production-ready template for building OpenClaw skills with Python.

## Quick Start

```bash
# 1. Copy the template
cp -r skill_template my_awesome_skill

# 2. Customize configuration
vim config.json

# 3. Implement your logic
vim src/main.py

# 4. Run tests
python -m pytest tests/

# 5. Test manually
python examples/example.py
```

## Features

### Configuration Management
- Dataclass-based config with type safety
- Environment variable substitution
- Validation hooks
- Multiple environments (dev/staging/prod)

### Output Formats
Built-in support for:
- `json` - Machine-readable, schema-validated
- `text` - Human-readable, pipe-friendly
- `markdown` - Documentation-ready

### Error Handling
- Graceful degradation
- Actionable error messages
- Structured error responses
- Automatic retries with backoff

### Testing
- pytest-based test suite
- Mock/stub patterns
- Fixture examples
- Coverage reporting

## File Structure

```
my_skill/
├── SKILL.md          # Skill documentation (read by OpenClaw)
├── package.json      # NPM metadata
├── config.json       # Default configuration
├── src/
│   ├── __init__.py
│   └── main.py       # Your implementation
├── tests/
│   └── test_main.py  # Unit tests
└── examples/
    └── example.py    # Usage examples
```

## Configuration

Edit `config.json`:

```json
{
  "skill_name": "My Awesome Skill",
  "settings": {
    "debug": false,
    "timeout": 30
  },
  "api_keys": {
    "service": "${SERVICE_API_KEY}"
  }
}
```

Environment variables are substituted at runtime.

## Implementing Your Skill

### 1. Override validate_input()

```python
def validate_input(self, **kwargs) -> bool:
    """Validate before execution."""
    if "required_param" not in kwargs:
        self.error = "Missing required_param"
        return False
    return True
```

### 2. Override execute()

```python
def execute(self, **kwargs) -> Dict[str, Any]:
    """Your main logic here."""
    # Do work
    result = self.do_something(**kwargs)
    
    return {
        "success": True,
        "results": [result],
        "metadata": {...}
    }
```

### 3. Add custom output format

```python
def format_output(self, data: Dict[str, Any]) -> str:
    fmt = self.config.output_format
    if fmt == "custom":
        return self._format_custom(data)
    return super().format_output(data)
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test
pytest tests/test_main.py::TestSkillTemplate::test_execute_success
```

## Best Practices

1. **Never hardcode secrets** - Use config.json + env vars
2. **Validate inputs** - Override validate_input()
3. **Handle errors** - Return structured error responses
4. **Test everything** - Aim for 90%+ coverage
5. **Document in SKILL.md** - OpenClaw reads this

## Examples

See `examples/example.py` for working demonstrations:
- Basic usage
- Custom configuration
- Parameter handling
- Output formatting

## License

MIT - See LICENSE file

## Support

- Free tier: Community support (GitHub issues)
- Pro tier: Email support within 24 hours
- Enterprise: Direct Slack/Discord access
