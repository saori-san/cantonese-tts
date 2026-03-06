"""AI summarizer using Gemini API or fallback templates."""
import asyncio
from typing import List, Dict
from dataclasses import dataclass

from config import GEMINI_API_KEY, DEFAULT_SUMMARY_MAX_TOKENS, SUMMARY_TEMPERATURE


@dataclass
class StorySummary:
    """Represents a summarized story."""
    title: str
    url: str
    hn_url: str
    score: int
    by: str
    descendants: int
    summary: str
    summary_source: str = "template"


class GeminiSummarizer:
    """Generates summaries using Gemini API."""
    
    GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
    
    def __init__(self, api_key: str = GEMINI_API_KEY):
        self.api_key = api_key
        self.available = bool(api_key)
    
    async def summarize(self, title: str, url: str, score: int, comments: int) -> str:
        """Generate AI summary for a story."""
        if not self.available:
            raise ValueError("Gemini API key not configured")
        
        prompt = f"""You are a tech newsletter writer. Summarize this HackerNews story for busy professionals.

Story Title: {title}
URL: {url}
Points: {score}
Comments: {comments}

Generate a 3-paragraph summary with these sections:
1. **Why it matters**: What's the significance?
2. **Key takeaway**: Main insight or learning
3. **For builders**: Actionable implication for developers/engineers

Keep it informative but concise (150-200 words total)."""
        
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.GEMINI_API_URL}?key={self.api_key}",
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {
                            "temperature": SUMMARY_TEMPERATURE,
                            "maxOutputTokens": DEFAULT_SUMMARY_MAX_TOKENS
                        }
                    }
                ) as response:
                    if response.status != 200:
                        error = await response.text()
                        raise RuntimeError(f"Gemini API error: {response.status} - {error}")
                    
                    data = await response.json()
                    if "candidates" in data and data["candidates"]:
                        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
                    raise RuntimeError("No candidates in response")
        except Exception as e:
            raise RuntimeError(f"Failed to summarize: {e}")


class TemplateSummarizer:
    """Fallback summarizer using templates."""
    
    def summarize(self, title: str, url: str, score: int, comments: int) -> str:
        """Generate template-based summary."""
        return f"""**Why it matters:** {title} represents a significant development worth following.

**Key takeaway:** This story has gained {score} upvotes and {comments} comments, indicating strong community interest.

**For builders:** Consider how this might impact your work or present opportunities."""


class SmartSummarizer:
    """Auto-selects best available summarizer."""
    
    def __init__(self, api_key: str = GEMINI_API_KEY):
        self.gemini = GeminiSummarizer(api_key)
        self.template = TemplateSummarizer()
        self.use_gemini = self.gemini.available
    
    async def summarize_story(self, story) -> StorySummary:
        """Summarize a single story."""
        if self.use_gemini:
            try:
                summary = await self.gemini.summarize(
                    story.title, story.url, story.score, story.descendants
                )
                source = "gemini"
            except Exception:
                summary = self.template.summarize(
                    story.title, story.url, story.score, story.descendants
                )
                source = "template"
        else:
            summary = self.template.summarize(
                story.title, story.url, story.score, story.descendants
            )
            source = "template"
        
        return StorySummary(
            title=story.title,
            url=story.url,
            hn_url=story.hn_url,
            score=story.score,
            by=story.by,
            descendants=story.descendants,
            summary=summary,
            summary_source=source
        )
    
    async def summarize_stories(self, stories: List) -> List[StorySummary]:
        """Summarize multiple stories concurrently."""
        tasks = [self.summarize_story(s) for s in stories]
        return await asyncio.gather(*tasks)


if __name__ == "__main__":
    # Test
    from hn_fetcher import SyncFetcher
    
    print("Testing summarizer...")
    stories = SyncFetcher().fetch_stories(2)
    
    summarizer = SmartSummarizer()
    print(f"Using {summarizer.summarize_stories.__name__}")
    print(f"Gemini available: {summarizer.use_gemini}")
    
    for story in stories:
        print(f"\n--- {story.title} ---")
        result = asyncio.run(summarizer.summarize_story(story))
        print(result.summary[:200] + "...")