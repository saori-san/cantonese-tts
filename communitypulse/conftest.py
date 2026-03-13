"""pytest configuration for CommunityPulse"""
import pytest
import asyncio
import tempfile
import os
from pathlib import Path

@pytest.fixture
def event_loop():
    """Create an instance of the default event loop for each test case."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
async def temp_db():
    """Provide a temporary database for testing."""
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from database_optimized import OptimizedDatabase
    
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
        db_path = f.name
    
    db = OptimizedDatabase(db_path)
    try:
        yield db
    finally:
        os.unlink(db_path)

@pytest.fixture
def sample_messages():
    """Sample message data for testing."""
    from datetime import datetime, timedelta
    base = datetime.now()
    return [
        {
            'message_id': f'm{i}',
            'guild_id': 'g1',
            'user_id': f'u{i % 10}',
            'timestamp': base - timedelta(minutes=i),
            'content': f'Test message {i}'
        }
        for i in range(100)
    ]

@pytest.fixture
def mock_tier_limits():
    """Mock tier limit configuration."""
    return {
        'free': {'max_guilds': 1, 'max_messages': 10000},
        'pro': {'max_guilds': 3, 'max_messages': 100000},
    }
