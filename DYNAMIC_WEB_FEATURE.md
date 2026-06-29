# Dynamic Web Scraping Feature

## Overview
The chatbot now fetches answers **dynamically in real-time** from the official Kerala Startup Mission website: https://startupmission.kerala.gov.in/

## How It Works

### 1. Real-Time Web Fetching
Every time a user asks a question, the system:
- Fetches live content from the KSUM website
- Searches for relevant pages based on query keywords
- Extracts clean text content from the website
- Combines it with local knowledge base (if available)

### 2. Sources Priority
1. **Live Website Content** (Primary) - Always fetched fresh
2. **Local Knowledge Base** (Secondary) - Uploaded documents

### 3. Implementation Details

**New Files Added:**
- `backend/web_scraper.py` - Web scraping module using httpx and BeautifulSoup4

**Modified Files:**
- `backend/main.py` - Integrated web scraper into chat endpoint
- `backend/requirements.txt` - Added beautifulsoup4 dependency
- `README.md` - Updated documentation

### 4. Key Features

✅ **Real-time data** - Fetches current information from KSUM website
✅ **Smart search** - Identifies relevant pages based on keywords
✅ **Fallback support** - Local documents still available as backup
✅ **Source attribution** - Shows where information came from
✅ **Fast responses** - Async implementation for quick fetching

### 5. Supported Query Types

The scraper automatically identifies and fetches relevant pages for:
- Programs and initiatives
- Incubation services
- Funding schemes
- Accelerator programs
- Events and workshops
- General information

### 6. Example Usage

**User:** "What programs does Kerala Startup Mission offer?"

**System:**
1. Fetches live content from https://startupmission.kerala.gov.in/
2. Searches local knowledge base
3. Combines both sources
4. Sends to Ollama LLM with context
5. Returns answer with source attribution

## Technical Stack

- **httpx** - Async HTTP requests
- **BeautifulSoup4** - HTML parsing
- **FastAPI** - REST API framework
- **Ollama (llama3.2:3b)** - Language model

## Benefits

1. **Always Current** - No need to manually update knowledge base
2. **Authoritative** - Information directly from official source
3. **Comprehensive** - Combines multiple sources
4. **Transparent** - Shows data sources to users
5. **Scalable** - Easy to extend to other websites

## Future Enhancements

- [ ] Cache frequently accessed pages (5-10 min TTL)
- [ ] Add more KSUM subdomains (programs, events, etc.)
- [ ] Implement sitemap crawling for deeper content
- [ ] Add semantic search across website
- [ ] Multi-language support

## Testing

Run the test script to verify web scraping:
```bash
cd backend
python test_webscraper.py
```

## Performance

- Average fetch time: 2-4 seconds
- Timeout: 15 seconds
- Content limit: ~2500 characters per page
- Concurrent requests: Supported via async
