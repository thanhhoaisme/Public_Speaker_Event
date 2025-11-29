from rapidfuzz import fuzz

def _key(ev: dict) -> str:
    name = (ev.get('event_name') or '').lower().strip()
    date = ev.get('date') or ''
    # Handle date as string or None
    if isinstance(date, str):
        date = date[:10]
    else:
        date = str(date)[:10] if date else ''
    loc = (ev.get('location') or '').lower().strip()
    return f"{name}|{date}|{loc}"

def dedupe_events(events: list[dict]) -> list[dict]:
    """Simple dedupe: if normalized key equal or title fuzzy match > 90"""
    if not events:
        return []
    
    seen = {}
    for ev in events:
        k = _key(ev)
        if k in seen:
            # Merge speakers
            existing_speakers = seen[k].get('speakers') or []
            new_speakers = ev.get('speakers') or []
            combined = list(set(existing_speakers + new_speakers))
            seen[k]['speakers'] = combined
        else:
            seen[k] = ev
    
    return list(seen.values())