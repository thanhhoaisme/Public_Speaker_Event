import os
from openai import OpenAI
import asyncio
from core.config import OPENAI_API_KEY

# Initialize OpenAI client (v1.0+ style)
client = OpenAI(api_key=OPENAI_API_KEY)

EXTRACTION_PROMPT = '''
Extract all events from this text as JSON array.
Each event must have: event_name, date, location, url, speakers (array).
If no events found, return [].
Only return valid JSON, no explanation.

Text:
"""
{raw_text}
"""
'''

async def extract_events_with_gpt(raw_text: str, max_tokens: int = 2048) -> list:
    """Call OpenAI (GPT) to parse raw text to JSON list of events.
    Returns Python list (may be empty).
    """
    if not OPENAI_API_KEY:
        return []

    # Make OpenAI call asynchronously using asyncio.to_thread to avoid blocking
    def sync_call():
        try:
            prompt = EXTRACTION_PROMPT.format(raw_text=raw_text[:20000])
            print(f"[GPT] Sending {len(prompt)} chars to GPT-4o-mini...")
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=0
            )
            
            text = response.choices[0].message.content
            print(f"[GPT] Response: {text[:200]}...")
            
            # Strip markdown code blocks if present
            import json
            text = text.strip()
            if text.startswith("```"):
                # Remove ```json or ``` wrapper
                lines = text.split('\n')
                text = '\n'.join(lines[1:-1]) if len(lines) > 2 else text
                text = text.strip()
            
            # Try to parse JSON
            try:
                result = json.loads(text)
            except json.JSONDecodeError as e:
                print(f"[GPT] JSON parse error: {e}")
                # Try to fix common issues
                # Remove trailing commas before ] or }
                import re
                text = re.sub(r',\s*([}\]])', r'\1', text)
                try:
                    result = json.loads(text)
                    print(f"[GPT] Fixed JSON successfully")
                except:
                    print(f"[GPT] Could not fix JSON, returning empty list")
                    return []
            
            print(f"[GPT] Parsed {len(result)} events")
            return result
        except Exception as e:
            print(f"[GPT] Error: {str(e)}")
            return []

    return await asyncio.to_thread(sync_call)