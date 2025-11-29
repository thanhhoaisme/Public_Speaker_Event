from dateutil import parser
from datetime import datetime

def normalize_event(ev: dict) -> dict:
    """Normalize fields and ensure keys exist. Keep gracefully handling missing data."""
    out = {}
    out['event_name'] = ev.get('event_name') or ev.get('name') or ''
    
    # normalize date to ISO if possible
    d = ev.get('date')
    if d:
        # Handle dict format (with start/end dates)
        if isinstance(d, dict):
            d = d.get('start') or d.get('end') or ''
        
        try:
            dt = parser.parse(str(d))
            out['date'] = dt.isoformat()
        except Exception:
            out['date'] = str(d) if d else None
    else:
        out['date'] = None


    loc = ev.get('location') or ev.get('venue') or ''
    # simple online detection
    if isinstance(loc, str) and ('online' in loc.lower() or 'zoom' in loc.lower()):
        out['location'] = 'Online'
    else:
        out['location'] = loc or None


    out['url'] = ev.get('url') or None
    sp = ev.get('speakers') or ev.get('speaker') or []
    if isinstance(sp, str):
        sp = [sp]
    out['speakers'] = sp
    return out