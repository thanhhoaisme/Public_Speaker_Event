import asyncio
from services.crawler_firecrawl import crawl_for_speaker
from services.parser_gpt import extract_events_with_gpt
from utils.deduplicate import dedupe_events
from utils.response_formatter import normalize_event

async def search_and_extract(speaker_name: str) -> dict:
    """Orchestrator: crawl candidate pages, parse each with GPT, merge & dedupe."""
    crawled = await crawl_for_speaker(speaker_name)
    
    print(f"[DEBUG] Crawled {len(crawled)} pages")

    # For each crawled page, call GPT extraction (concurrently)
    parse_tasks = []
    for page in crawled:
        raw = page.get("text") or ""
        print(f"[DEBUG] Page URL: {page.get('url')}, Text length: {len(raw)}, Has error: {'error' in page}")
        if raw:
            parse_tasks.append(extract_events_with_gpt(raw))

    parse_results = await asyncio.gather(*parse_tasks, return_exceptions=True)
    
    print(f"[DEBUG] GPT parsed {len(parse_results)} results")

    # Flatten list of lists
    events = []
    for pr in parse_results:
        if isinstance(pr, Exception):
            print(f"[DEBUG] Parse exception: {str(pr)}")
            continue
        if isinstance(pr, list):
            print(f"[DEBUG] Found {len(pr)} events in this result")
            for ev in pr:
                normalized = normalize_event(ev)
                events.append(normalized)

    deduped = dedupe_events(events)#remove duplicateion and merge speakers
    # sort by date if available
    events_sorted = sorted(deduped, key=lambda x: x.get("date") or "")

    return {"events": events_sorted, "meta": {"found": len(events_sorted)}}
    #Sort (date) → return dict { "events": [...], "meta": {...} } to events_controller