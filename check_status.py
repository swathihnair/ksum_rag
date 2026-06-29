"""Comprehensive status check for KSUM Chatbot"""
import asyncio
import httpx
from pathlib import Path

BACKEND_URL = "http://127.0.0.1:8000"
FRONTEND_URL = "http://localhost:5173"

async def check_backend():
    print("\n🔍 Checking Backend...")
    print("-" * 60)
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(f"{BACKEND_URL}/health")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Backend is RUNNING")
                print(f"   URL: {BACKEND_URL}")
                print(f"   Model: {data.get('model')}")
                print(f"   Documents: {data.get('documents')}")
                print(f"   Chunks: {data.get('chunks')}")
                return True
            else:
                print(f"❌ Backend returned status {response.status_code}")
                return False
    except httpx.ConnectError:
        print(f"❌ Backend is NOT RUNNING at {BACKEND_URL}")
        print("   Start it with: cd backend && python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

async def check_frontend():
    print("\n🔍 Checking Frontend...")
    print("-" * 60)
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(FRONTEND_URL)
            if response.status_code == 200:
                print(f"✅ Frontend is RUNNING")
                print(f"   URL: {FRONTEND_URL}")
                print(f"   Open in browser: {FRONTEND_URL}")
                return True
            else:
                print(f"❌ Frontend returned status {response.status_code}")
                return False
    except httpx.ConnectError:
        print(f"❌ Frontend is NOT RUNNING at {FRONTEND_URL}")
        print("   Start it with: cd frontend && npm run dev")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

async def check_ollama():
    print("\n🔍 Checking Ollama...")
    print("-" * 60)
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get("http://127.0.0.1:11434/api/tags")
            if response.status_code == 200:
                print(f"✅ Ollama is RUNNING")
                data = response.json()
                models = [m['name'] for m in data.get('models', [])]
                print(f"   Models: {', '.join(models) if models else 'None'}")
                if 'llama3.2:3b' in models:
                    print(f"   ✅ Required model (llama3.2:3b) is available")
                else:
                    print(f"   ⚠️  Required model (llama3.2:3b) not found")
                    print(f"   Run: ollama pull llama3.2:3b")
                return True
            else:
                print(f"❌ Ollama returned status {response.status_code}")
                return False
    except httpx.ConnectError:
        print(f"❌ Ollama is NOT RUNNING")
        print("   Start it with: ollama serve")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

async def test_web_scraping():
    print("\n🔍 Testing Web Scraping...")
    print("-" * 60)
    try:
        from backend.web_scraper import WebScraper
        scraper = WebScraper()
        content = await scraper.fetch_page_content("https://startupmission.kerala.gov.in/")
        if content and len(content) > 100:
            print(f"✅ Web Scraping is WORKING")
            print(f"   Fetched {len(content)} characters from KSUM website")
            print(f"   Preview: {content[:150]}...")
            return True
        else:
            print(f"❌ Web scraping returned insufficient content")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

async def test_full_chat():
    print("\n🔍 Testing Full Chat Flow...")
    print("-" * 60)
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                f"{BACKEND_URL}/chat",
                json={
                    "message": "What is Kerala Startup Mission?",
                    "session_id": "status-check"
                }
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Chat is WORKING")
                print(f"   Question: What is Kerala Startup Mission?")
                print(f"   Answer length: {len(data.get('answer', ''))} characters")
                print(f"   Sources: {len(data.get('sources', []))}")
                
                # Check if live source is present
                sources = data.get('sources', [])
                has_live = any('Live' in s.get('document', '') for s in sources)
                if has_live:
                    print(f"   ✅ Live website data included")
                else:
                    print(f"   ⚠️  No live website data in sources")
                
                return True
            else:
                print(f"❌ Chat returned status {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def check_files():
    print("\n🔍 Checking Required Files...")
    print("-" * 60)
    
    required_files = [
        "backend/main.py",
        "backend/web_scraper.py",
        "backend/rag.py",
        "backend/memory.py",
        "backend/requirements.txt",
        "frontend/src/main.jsx",
        "frontend/package.json",
    ]
    
    all_exist = True
    for file in required_files:
        path = Path(file)
        if path.exists():
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file} MISSING")
            all_exist = False
    
    return all_exist

async def main():
    print("\n" + "=" * 60)
    print("  KSUM RAG CHATBOT - COMPREHENSIVE STATUS CHECK")
    print("=" * 60)
    
    files_ok = check_files()
    backend_ok = await check_backend()
    frontend_ok = await check_frontend()
    ollama_ok = await check_ollama()
    scraping_ok = await test_web_scraping()
    chat_ok = await test_full_chat()
    
    print("\n" + "=" * 60)
    print("  SUMMARY")
    print("=" * 60)
    print(f"  Files:        {'✅ OK' if files_ok else '❌ ISSUES'}")
    print(f"  Backend:      {'✅ OK' if backend_ok else '❌ NOT RUNNING'}")
    print(f"  Frontend:     {'✅ OK' if frontend_ok else '❌ NOT RUNNING'}")
    print(f"  Ollama:       {'✅ OK' if ollama_ok else '❌ NOT RUNNING'}")
    print(f"  Web Scraping: {'✅ OK' if scraping_ok else '❌ ISSUES'}")
    print(f"  Chat Flow:    {'✅ OK' if chat_ok else '❌ ISSUES'}")
    print("=" * 60)
    
    if all([files_ok, backend_ok, frontend_ok, ollama_ok, scraping_ok, chat_ok]):
        print("\n🎉 ALL SYSTEMS OPERATIONAL!")
        print(f"\n👉 Open {FRONTEND_URL} in your browser to use the chatbot")
        print(f"👉 Or open test_chatbot.html for a simple test interface")
    else:
        print("\n⚠️  SOME COMPONENTS NEED ATTENTION")
        print("\nQuick Start Commands:")
        if not backend_ok:
            print("  cd backend && python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000")
        if not frontend_ok:
            print("  cd frontend && npm run dev")
        if not ollama_ok:
            print("  ollama serve")
    
    print()

if __name__ == "__main__":
    asyncio.run(main())
