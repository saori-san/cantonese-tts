#!/usr/bin/env python3
"""Database layer for CommunityPulse."""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List
from collections import defaultdict

class JsonBackend:
    """JSON file backend."""
    
    def __init__(self, data_file: Path = Path("analytics_data.json")):
        self.data_file = data_file
        self.message_count = defaultdict(lambda: defaultdict(int))
        self.hourly_activity = defaultdict(lambda: defaultdict(int))
        self._load()
    
    def _load(self):
        if self.data_file.exists():
            try:
                with open(self.data_file) as f:
                    data = json.load(f)
                    for g, users in data.get("messages", {}).items():
                        for u, c in users.items():
                            self.message_count[g][u] = c
            except Exception as e:
                print(f"Could not load: {e}")
    
    def _save(self):
        data = {
            "messages": dict(self.message_count),
            "hourly": dict(self.hourly_activity)
        }
        with open(self.data_file, "w") as f:
            json.dump(data, f)
    
    async def track_message(self, guild_id: str, user_id: str, channel_id: str):
        hour = datetime.now().strftime("%Y-%m-%dT%H")
        self.message_count[guild_id][user_id] += 1
        self.hourly_activity[guild_id][hour] += 1
        if sum(self.message_count[guild_id].values()) % 10 == 0:
            self._save()
    
    async def get_guild_stats(self, guild_id: str) -> Optional[Dict]:
        if guild_id not in self.message_count:
            return None
        messages = dict(self.message_count[guild_id])
        return {
            "total_messages": sum(messages.values()),
            "unique_users": len(messages),
            "top_users": sorted(messages.items(), key=lambda x: x[1], reverse=True)[:5]
        }
