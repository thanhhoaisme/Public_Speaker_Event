import httpx
import asyncio
import re
from core.config import FIRECRAWL_API_KEY, REQUEST_TIMEOUT
from urllib.parse import quote_plus

FIRECRAWL_API = "https://api.firecrawl.dev/v1/scrape"  

async def crawl_firecrawl_url(http_client: httpx.AsyncClient, url: str) -> dict:
    """Call Firecrawl to extract textual content for a single URL."""
    headers = {
        "Content-Type": "application/json"
    }
    if FIRECRAWL_API_KEY:
        headers["Authorization"] = f"Bearer {FIRECRAWL_API_KEY}"

    payload = {
        "url": url,
        "formats": ["markdown", "html"]
    }
    
    try:
        resp = await http_client.post(FIRECRAWL_API, json=payload, headers=headers, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        
        # Extract text from response
        text = ""
        if "data" in data:
            text = data["data"].get("markdown") or data["data"].get("html") or data["data"].get("content") or ""
        else:
            text = data.get("markdown") or data.get("html") or data.get("content") or ""
            
        return {"url": url, "text": text, "source": "firecrawl", "raw": data}
    except Exception as e:
        return {"url": url, "text": "", "error": str(e), "source": "firecrawl"}

async def search_event_urls_by_speaker(http_client: httpx.AsyncClient, speaker_name: str) -> list:
    """Use DuckDuckGo HTML search to find event URLs for a speaker."""
    speaker_name = speaker_name.strip()
    if not speaker_name:
        return []

    # Build search query
    query = quote_plus(f"{speaker_name} events site:eventbrite.com OR site:meetup.com OR conference")
    ddg_search_url = "https://html.duckduckgo.com/html/"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    }

    try:
        resp = await http_client.post(ddg_search_url, data={"q": query}, headers=headers, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        html = resp.text

        print(f"[DEBUG] DuckDuckGo returned {len(html)} chars")
        
        urls = []
        import urllib.parse
        
        # Extract URLs from DuckDuckGo HTML response
        # Try uddg parameter first, fallback to direct href parsing
        all_found_urls = []
        for m in re.finditer(r'uddg=([^&"]+)|href=\"(https?://[^\"]+)\"', html):
            url = m.group(1) or m.group(2)
            if not url:
                continue
                
            # Decode if URL encoded
            try:
                url = urllib.parse.unquote(url) if m.group(1) else url
            except:
                continue
            
            if url not in all_found_urls and len(url) < 300:
                all_found_urls.append(url)
            
            # Skip social media and internal URLs
            if any(skip in url.lower() for skip in [
                "facebook.com", "twitter.com", "x.com", "instagram.com",
                "linkedin.com", "youtube.com", "duckduckgo.com"
            ]):
                continue
            
            # Filter for event platform URLs
            if any(pattern in url.lower() for pattern in [
                "eventbrite.com/e/",      # Specific Eventbrite event
                "meetup.com/events",      # Meetup event (removed trailing /)
                "events/",                # Generic event pages
                "conference",             # Conference sites
            ]):
                if url not in urls and len(url) < 300:
                    urls.append(url)
                    print(f"[DEBUG] ✅ Accepted URL: {url}")
                if len(urls) >= 5:
                    break
        
        # Debug: show first 10 URLs found
        print(f"[DEBUG] Sample URLs from DuckDuckGo (first 10):")
        for u in all_found_urls[:10]:
            print(f"  - {u}")
        
        print(f"[DEBUG] Found {len(urls)} URLs for '{speaker_name}'")
        return urls
        
    except Exception as e:
        print(f"[DEBUG] DuckDuckGo search failed: {str(e)}")
        return []

async def crawl_for_speaker(speaker_name: str) -> list:
    """Top-level: search candidate URLs, then fetch each with Firecrawl concurrently."""
    async with httpx.AsyncClient() as client:
        urls = await search_event_urls_by_speaker(client, speaker_name)
        if not urls:
            print(f"[DEBUG] No URLs found for speaker '{speaker_name}'")
            return []

        tasks = [crawl_firecrawl_url(client, u) for u in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        normalized = []
        for r in results:
            if isinstance(r, Exception):
                normalized.append({"url": None, "text": "", "error": str(r)})
            else:
                normalized.append(r)
        return normalized


