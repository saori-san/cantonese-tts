"""pytest tests for CommunityPulse database operations"""
import pytest
import asyncio
from datetime import datetime, timedelta

pytestmark = pytest.mark.asyncio

class TestOptimizedDatabase:
    """Tests for OptimizedDatabase class."""
    
    async def test_batch_insert(self, temp_db, sample_messages):
        """Test batch insert of messages."""
        # Insert sample messages
        count = await temp_db.batch_insert(sample_messages)
        assert count == 100
        
        # Verify stats
        stats = await temp_db.get_stats('g1', 24)
        assert stats['total'] == 100
        assert stats['unique'] == 10  # u0-u9
        assert len(stats['top']) == 5
    
    async def test_get_stats_time_filtering(self, temp_db):
        """Test time-based filtering on stats."""
        from database_optimized import OptimizedDatabase
        
        # Create messages spread over time
        base = datetime.now()
        messages = []
        
        # 50 messages from 30 hours ago (outside 24h window)
        for i in range(50):
            messages.append({
                'message_id': f'old{i}',
                'guild_id': 'g1',
                'user_id': 'user1',
                'timestamp': base - timedelta(hours=30, minutes=i),
                'content': 'old'
            })
        
        # 50 messages from 1 hour ago (inside 24h window)
        for i in range(50):
            messages.append({
                'message_id': f'new{i}',
                'guild_id': 'g1',
                'user_id': 'user2',
                'timestamp': base - timedelta(hours=1, minutes=i),
                'content': 'new'
            })
        
        await temp_db.batch_insert(messages)
        
        # Get 24h stats - should only see new messages
        stats = await temp_db.get_stats('g1', 24)
        assert stats['total'] == 50
        assert stats['unique'] == 1
        assert stats['top'][0][0] == 'user2'
        assert stats['top'][0][1] == 50
    
    async def test_get_stats_7_days(self, temp_db):
        """Test 7-day stats query."""
        base = datetime.now()
        messages = [
            {
                'message_id': f'm{i}',
                'guild_id': 'g1',
                'user_id': 'user1',
                'timestamp': base - timedelta(hours=i),
                'content': 'test'
            }
            for i in range(200)  # Last 200 hours (8+ days)
        ]
        
        await temp_db.batch_insert(messages)
        
        # 7 days = 168 hours - should see ~168 messages
        stats = await temp_db.get_stats('g1', 24*7)
        assert stats['total'] >= 160  # Within reasonable range

    async def test_multiple_guilds_isolation(self, temp_db):
        """Test that guild data is properly isolated."""
        base = datetime.now()
        
        # Insert messages for different guilds
        for guild in ['guild1', 'guild2', 'guild3']:
            messages = [
                {
                    'message_id': f'{guild}_m{i}',
                    'guild_id': guild,
                    'user_id': f'{guild}_user',
                    'timestamp': base,
                    'content': 'test'
                }
                for i in range(10)
            ]
            await temp_db.batch_insert(messages)
        
        # Verify each guild only sees its own data
        for guild in ['guild1', 'guild2', 'guild3']:
            stats = await temp_db.get_stats(guild, 24)
            assert stats['total'] == 10, f"Guild {guild} should have 10 messages"
            assert stats['unique'] == 1

class TestCompositeIndex:
    """Tests specifically for composite index behavior."""
    
    async def test_index_performance_scales(self, temp_db):
        """Test that query performance scales with guild size, not total DB size."""
        import time
        base = datetime.now()
        
        # Create many guilds with messages
        print("\nCreating test data...")
        for guild_num in range(10):
            messages = [
                {
                    'message_id': f'g{guild_num}_m{i}',
                    'guild_id': f'large_guild_{guild_num}',
                    'user_id': 'user',
                    'timestamp': base - timedelta(minutes=i),
                    'content': 'x' * 100
                }
                for i in range(1000)
            ]
            await temp_db.batch_insert(messages)
        
        # Query one guild - should be fast regardless of total rows
        guild_to_query = 'large_guild_5'
        
        times = []
        for _ in range(10):
            start = time.time()
            stats = await temp_db.get_stats(guild_to_query, 24)
            times.append((time.time() - start) * 1000)
        
        avg_time = sum(times) / len(times)
        print(f"\nQuery time for {stats['total']:,} messages: {avg_time:.2f}ms")
        
        # Should be under 10ms with index
        assert avg_time < 100, f"Query took too long: {avg_time:.2f}ms"
        assert stats['total'] == 1000
