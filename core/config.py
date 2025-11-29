import os
from dotenv import load_dotenv

load_dotenv()

FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT" , "15"))

# Basic validation
if not FIRECRAWL_API_KEY:
    FIRECRAWL_API_KEY = None

if not OPENAI_API_KEY:
    OPENAI_API_KEY = None