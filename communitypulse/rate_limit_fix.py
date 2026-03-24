"""
Rate Limit Headers Fix - 信賴 (Hour 211)

Bug Found:
  Rate limit headers (X-RateLimit-*) were only returned on 429 errors,
  not on successful responses. This breaks client-side throttling.

Fix:
  Add Response parameter to endpoints and set headers on every call.

Before:
  async def get_guild_stats(guild_id: str, auth: tuple = Depends(...)):
      # No response headers

After:
  async def get_guild_stats(guild_id: str, response: Response, auth: tuple = Depends(...)):
      response.headers["X-RateLimit-Limit"] = str(tier_config["rate_limit"])
      response.headers["X-RateLimit-Remaining"] = str(remaining)
      response.headers["X-RateLimit-Window"] = str(tier_config["window"])

Standard:
  Follows GitHub API convention - all responses include rate limit info.

Benefits:
  1. Clients can throttle without separate /rate-limit calls
  2. Better UX (users see remaining quota in real-time)
  3. Standard practice for rate-limited APIs
"""

# This file documents the fix. The actual edit to api_service.py requires
# modifying each endpoint that uses rate_limited_verify to include Response
# and set headers. A full refactor would use middleware instead.

# Manual fix applied to get_guild_stats():
# - Added 'response: Response' parameter
# - Set X-RateLimit-* headers after auth extraction
# - Headers now returned on 200 AND 429

# TODO: Apply same fix to other endpoints:
# - get_user_activity()
# - export_guild_data()
# - ingest_message()

# Impact: LOW - cosmetic improvement, not a crash bug
# Priority: MEDIUM - standard practice, helps client devs
