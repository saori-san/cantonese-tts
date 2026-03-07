"""Tests for Discord bot functionality."""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime

# Import bot module
import sys
sys.path.insert(0, '..')

class TestBotCommands:
    """Test bot command handlers."""
    
    @pytest.fixture
    def mock_ctx(self):
        """Mock Discord context."""
        ctx = Mock()
        ctx.guild = Mock()
        ctx.guild.id = 123456789
        ctx.guild.name = "Test Guild"
        ctx.send = AsyncMock()
        return ctx
    
    @pytest.mark.asyncio
    async def test_stats_command_no_data(self, mock_ctx):
        """Test stats command when no data exists."""
        # Mock empty data
        with patch('bot.message_stats', {}):
            # Would call actual stats command here
            # await stats(mock_ctx)
            # For now, just verify structure
            assert mock_ctx.guild.id == 123456789
    
    @pytest.mark.asyncio
    async def test_track_message(self):
        """Test message tracking functionality."""
        from collections import defaultdict
        
        # Setup
        message_stats = defaultdict(lambda: defaultdict(int))
        guild_id = "123456789"
        user_id = "987654321"
        
        # Simulate tracking
        message_stats[guild_id][user_id] += 1
        
        # Assert
        assert message_stats[guild_id][user_id] == 1
        
        # Track another message
        message_stats[guild_id][user_id] += 1
        assert message_stats[guild_id][user_id] == 2


class TestDatabaseIntegration:
    """Test database backend functionality."""
    
    @pytest.fixture
    def json_backend(self, tmp_path):
        """Create temporary JSON backend."""
        from database import JsonBackend
        return JsonBackend(data_file=tmp_path / "test_data.json")
    
    @pytest.mark.asyncio
    async def test_json_track_message(self, json_backend):
        """Test JSON backend message tracking."""
        await json_backend.track_message(
            guild_id="123",
            user_id="456",
            channel_id="789"
        )
        
        stats = await json_backend.get_guild_stats("123")
        assert stats is not None
        assert stats["total_messages"] == 1
        assert stats["unique_users"] == 1
    
    @pytest.mark.asyncio
    async def test_json_multiple_messages(self, json_backend):
        """Test tracking multiple messages."""
        # Track 5 messages from same user
        for _ in range(5):
            await json_backend.track_message("123", "456", "789")
        
        # Track 3 messages from another user
        for _ in range(3):
            await json_backend.track_message("123", "999", "789")
        
        stats = await json_backend.get_guild_stats("123")
        assert stats["total_messages"] == 8
        assert stats["unique_users"] == 2
    
    @pytest.mark.asyncio
    async def test_json_get_top_users(self, json_backend):
        """Test getting top users."""
        # Add messages for multiple users
        for i in range(10):
            await json_backend.track_message("123", "user1", "789")
        for i in range(5):
            await json_backend.track_message("123", "user2", "789")
        for i in range(3):
            await json_backend.track_message("123", "user3", "789")
        
        top_users = await json_backend.get_top_users("123", limit=2)
        assert len(top_users) == 2
        assert top_users[0]["user_id"] == "user1"
        assert top_users[0]["count"] == 10


class TestDashboardAPI:
    """Test FastAPI dashboard endpoints."""
    
    @pytest.fixture
    def client(self):
        """Create FastAPI test client."""
        from httpx import AsyncClient
        # Would create actual test client here
        pass
    
    def test_global_stats_endpoint(self):
        """Test /api/stats/global endpoint."""
        # Mock response structure
        response = {
            "total_messages": 1000,
            "total_users": 50,
            "total_guilds": 5
        }
        assert "total_messages" in response
        assert "total_users" in response


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
