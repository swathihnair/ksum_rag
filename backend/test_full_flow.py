"""Test full chat flow with web scraping"""
import asyncio
import httpx

async def test_chat():
    print("Testing Full Chat Flow with Web Scraping")
    print("=" * 70)
    
    # Test chat endpoint
    url = "http://127.0.0.1:8000/chat"
    payload = {
        "message": "What funding programs does Kerala Startup Mission offer?",
        "session_id": "test-flow"
    }
    
    print(f"\n📤 Sending: {payload['message']}")
    print("-" * 70)
    
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            
            print(f"\n✅ Response received!")
            print(f"\n📝 Answer:\n{data['answer']}\n")
            print(f"\n📚 Sources ({len(data['sources'])}):")
            for i, source in enumerate(data['sources'], 1):
                print(f"\n  {i}. {source['document']}")
                print(f"     Score: {source['score']}")
                print(f"     Preview: {source['preview'][:150]}...")
            
            print("\n" + "=" * 70)
            print("✅ Full flow working correctly!")
            
    except httpx.ConnectError:
        print("❌ ERROR: Cannot connect to backend. Is it running?")
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == "__main__":
    asyncio.run(test_chat())
