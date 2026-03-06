#!/usr/bin/env python3
"""
IRC Digest Generator - Summarize IRC channel activity
Direction: 更多技能 (More Skills)
"""

import json
import re
from datetime import datetime
from pathlib import Path
from collections import Counter
from typing import List, Dict

class IRCDigest:
    """Generate IRC channel digests"""
    
    def __init__(self, log_path: str = None):
        self.messages: List[Dict] = []
    
    def analyze_channel(self, channel: str = "#general", hours: int = 24) -> Dict:
        """Analyze IRC channel activity"""
        
        # Mock data for demonstration
        mock_messages = [
            {"time": "02:00", "nick": "alice", "message": "Has anyone tried the new Claude API?"},
            {"time": "02:05", "nick": "bob", "message": "Yes, the context window is huge now"},
            {"time": "02:10", "nick": "charlie", "message": "Cost seems higher though"},
            {"time": "02:15", "nick": "alice", "message": "Worth it for the quality IMO"},
            {"time": "02:30", "nick": "dave", "message": "What vector DB are you all using?"},
            {"time": "02:35", "nick": "eve", "message": "ChromaDB or Pinecone mostly"},
        ]
        
        self.messages = mock_messages
        unique_users = set(m["nick"] for m in self.messages)
        
        # Word frequency
        all_text = " ".join(m["message"] for m in self.messages)
        words = re.findall(r'\b[a-zA-Z]{4,}\b', all_text.lower())
        word_counts = Counter(words)
        
        summary = {
            "channel": channel,
            "period": f"last {hours}h",
            "generated_at": datetime.now().isoformat(),
            "statistics": {
                "total_messages": len(self.messages),
                "unique_users": len(unique_users)
            },
            "top_users": Counter(m["nick"] for m in self.messages).most_common(5),
            "top_topics": word_counts.most_common(10)
        }
        
        return summary
    
    def generate_markdown(self, summary: Dict) -> str:
        """Generate readable digest"""
        md = f"""# IRC Digest: {summary['channel']}

**Period**: {summary['period']} | **Generated**: {summary['generated_at'][:10]}

## Summary

- **{summary['statistics']['total_messages']}** messages from **{summary['statistics']['unique_users']}** users

## Top Users
"""
        for nick, count in summary['top_users']:
            md += f"- {nick}: {count} messages\n"
        
        md += "\n## Top Topics\n"
        for word, count in summary['top_topics']:
            md += f"- {word}: {count} mentions\n"
        
        return md


def main():
    """Generate IRC digest"""
    print("🌐 IRC Digest Generator")
    print("=" * 40)
    
    digest = IRCDigest()
    summary = digest.analyze_channel("#ai", hours=24)
    
    md_output = digest.generate_markdown(summary)
    
    # Save to file
    output_path = Path.home() / ".openclaw" / "workspace" / "irc_digest.md"
    output_path.write_text(md_output)
    
    print(md_output)
    print(f"Saved to: {output_path}")
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
