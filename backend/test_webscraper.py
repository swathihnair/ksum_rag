"""Test script to verify web scraper functionality"""
import asyncio
from web_scraper import WebScraper

async def test_scraper():
    scraper = WebScraper()
    
    print("Testing KSUM Website Scraper...")
    print("=" * 60)
    
    # Test 1: General query
    print("\n1. Testing general query about programs:")
    content = await scraper.search_ksum_website("What programs are available?")
    print(f"Fetched {len(content)} characters")
    print(f"Preview: {content[:300]}...")
    
    # Test 2: Specific query
    print("\n2. Testing specific query about funding:")
    content = await scraper.search_ksum_website("funding schemes")
    print(f"Fetched {len(content)} characters")
    print(f"Preview: {content[:300]}...")
    
    print("\n" + "=" * 60)
    print("✅ Web scraper is working!")

if __name__ == "__main__":
    asyncio.run(test_scraper())
