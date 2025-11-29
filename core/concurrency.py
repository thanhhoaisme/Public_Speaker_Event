import asyncio
from concurrent.futures import ThreadPoolExecutor

# Provide helper to run sync functions in a threadpool from async code
thread_pool = ThreadPoolExecutor(max_workers=8)

async def run_in_thread(fn, *args, **kwargs):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(thread_pool, lambda: fn(*args, **kwargs))

# Helper to gather with safe handling
async def gather_safe(*tasks):
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results