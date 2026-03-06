#!/usr/bin/env python3
"""
CommunityPulse Web Dashboard - FastAPI
Real-time analytics viewer for Discord communities.
"""

import os
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# Load data from bot
DATA_FILE = Path("analytics_data.json")

def load_analytics_data():
    """Load bot analytics data."""
    if DATA_FILE.exists():
        with open(DATA_FILE) as f:
            return json.load(f)
    return {"messages": {}, "hourly": {}}

app = FastAPI(title="CommunityPulse Dashboard", version="1.0")

# Serve static files
try:
    app.mount("/static", StaticFiles(directory="static"), name="static")
except:
    pass  # No static files yet

templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Main dashboard page."""
    data = load_analytics_data()
    
    # Calculate global stats
    total_guilds = len(data.get("messages", {}))
    total_messages = sum(
        sum(users.values()) 
        for users in data.get("messages", {}).values()
    )
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "total_guilds": total_guilds,
        "total_messages": total_messages
    })

@app.get("/api/guilds")
async def list_guilds():
    """List all guilds with basic stats."""
    data = load_analytics_data()
    messages = data.get("messages", {})
    
    guilds = []
    for guild_id, users in messages.items():
        total = sum(users.values())
        guilds.append({
            "guild_id": guild_id,
            "total_messages": total,
            "active_users": len(users),
            "last_activity": datetime.now().isoformat()  # Placeholder
        })
    
    return {"guilds": sorted(guilds, key=lambda x: x["total_messages"], reverse=True)}

@app.get("/api/guild/{guild_id}")
async def get_guild_stats(guild_id: str):
    """Get detailed stats for a specific guild."""
    data = load_analytics_data()
    messages = data.get("messages", {})
    hourly = data.get("hourly", {})
    
    if guild_id not in messages:
        raise HTTPException(status_code=404, detail="Guild not found")
    
    users = messages[guild_id]
    guild_hourly = hourly.get(guild_id, {})
    
    # Top users
    top_users = sorted(
        [{"user_id": k, "messages": v} for k, v in users.items()],
        key=lambda x: x["messages"],
        reverse=True
    )[:20]
    
    # Hourly activity (last 24 hours)
    now = datetime.now()
    hourly_chart = []
    for i in range(24):
        hour = (now - timedelta(hours=i)).strftime("%Y-%m-%dT%H")
        hourly_chart.append({
            "hour": hour,
            "count": guild_hourly.get(hour, 0)
        })
    hourly_chart.reverse()
    
    return {
        "guild_id": guild_id,
        "total_messages": sum(users.values()),
        "active_users": len(users),
        "top_users": top_users,
        "hourly_activity": hourly_chart
    }

@app.get("/api/stats/global")
async def global_stats():
    """Global statistics across all guilds."""
    data = load_analytics_data()
    messages = data.get("messages", {})
    hourly = data.get("hourly", {})
    
    total_messages = sum(sum(u.values()) for u in messages.values())
    total_users = len(set(
        uid for users in messages.values() for uid in users.keys()
    ))
    total_guilds = len(messages)
    
    # Peak hour globally
    hour_counts = defaultdict(int)
    for guild_hours in hourly.values():
        for h, count in guild_hours.items():
            hour_counts[h] += count
    
    peak_hour = max(hour_counts.items(), key=lambda x: x[1]) if hour_counts else ("N/A", 0)
    
    return {
        "total_messages": total_messages,
        "total_users": total_users,
        "total_guilds": total_guilds,
        "peak_hour": peak_hour[0],
        "peak_count": peak_hour[1]
    }

@app.get("/guild/{guild_id}", response_class=HTMLResponse)
async def guild_detail(request: Request, guild_id: str):
    """Guild detail page."""
    data = load_analytics_data()
    
    if guild_id not in data.get("messages", {}):
        raise HTTPException(status_code=404, detail="Guild not found")
    
    return templates.TemplateResponse("guild.html", {
        "request": request,
        "guild_id": guild_id
    })

# Simple HTML templates if templates/ doesn't exist
@app.get("/simple", response_class=HTMLResponse)
async def simple_dashboard():
    """Simple HTML dashboard without templates."""
    data = load_analytics_data()
    messages = data.get("messages", {})
    
    total_messages = sum(sum(u.values()) for u in messages.values())
    total_guilds = len(messages)
    
    # Generate HTML
    html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>CommunityPulse Dashboard</title>
    <style>
        body {{ font-family: system-ui, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f5f5f5; }}
        h1 {{ color: #7c3aed; }}
        .stats {{ display: flex; gap: 20px; margin: 20px 0; }}
        .stat-card {{ background: white; padding: 20px; border-radius: 8px; flex: 1; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .stat-value {{ font-size: 32px; font-weight: bold; color: #7c3aed; }}
        .guilds {{ background: white; padding: 20px; border-radius: 8px; margin-top: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #eee; }}
        th {{ background: #7c3aed; color: white; }}
        tr:hover {{ background: #f9f5ff; }}
        a {{ color: #7c3aed; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
    </style>
</head>
<body>
    <h1>📊 CommunityPulse Dashboard</h1>
    
    <div class="stats">
        <div class="stat-card">
            <div class="stat-value">{total_guilds}</div>
            <div>Guilds</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{total_messages:,}</div>
            <div>Total Messages</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{sum(len(u) for u in messages.values())}</div>
            <div>Active Users</div>
        </div>
    </div>
    
    <div class="guilds">
        <h2>Guilds</h2>
        <table>
            <tr><th>Guild ID</th><th>Messages</th><th>Users</th><th>Actions</th></tr>
"""
    
    for guild_id, users in sorted(messages.items(), key=lambda x: sum(x[1].values()), reverse=True)[:50]:
        total = sum(users.values())
        html += f"""
            <tr>
                <td>{guild_id}</td>
                <td>{total:,}</td>
                <td>{len(users)}</td>
                <td><a href="/api/guild/{guild_id}">JSON</a></td>
            </tr>
"""
    
    html += """
        </table>
    </div>
    
    <p style="text-align: center; color: #666; margin-top: 40px;">
        Generated by CommunityPulse ⭐
    </p>
</body>
</html>
"""
    
    return html

if __name__ == "__main__":
    import uvicorn
    import sys
    
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"🚀 Starting CommunityPulse Dashboard on http://localhost:{port}")
    uvicorn.run(app, host="0.0.0.0", port=port)