from __future__ import annotations

import re
from typing import List
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup


class WebScraper:
    def __init__(self, base_url: str = "https://startupmission.kerala.gov.in/"):
        self.base_url = base_url
        self.timeout = 15
        
    async def fetch_page_content(self, url: str) -> str:
        """Fetch and extract text content from a web page"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                response = await client.get(url)
                response.raise_for_status()
                
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Get text content
            text = soup.get_text(separator='\n', strip=True)
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            text = '\n'.join(line for line in lines if line)
            
            return text
        except Exception as e:
            return f"Error fetching content: {str(e)}"
    
    async def search_ksum_website(self, query: str) -> str:
        """Search and fetch relevant content from KSUM website"""
        try:
            # Fetch main page content
            main_content = await self.fetch_page_content(self.base_url)
            
            # Extract relevant sections based on query keywords
            query_lower = query.lower()
            relevant_content = []
            
            # Add main page content if relevant
            if any(keyword in main_content.lower() for keyword in query_lower.split()):
                relevant_content.append(f"From {self.base_url}:\n{main_content[:2000]}")
            
            # Try to fetch specific pages based on common topics
            topic_urls = {
                "program": f"{self.base_url}programs",
                "incubation": f"{self.base_url}incubation",
                "funding": f"{self.base_url}funding",
                "accelerator": f"{self.base_url}accelerator",
                "event": f"{self.base_url}events",
                "about": f"{self.base_url}about",
            }
            
            for keyword, url in topic_urls.items():
                if keyword in query_lower:
                    try:
                        content = await self.fetch_page_content(url)
                        if "error" not in content.lower()[:100]:
                            relevant_content.append(f"From {url}:\n{content[:1500]}")
                    except:
                        pass
            
            if relevant_content:
                return "\n\n---\n\n".join(relevant_content)
            else:
                return main_content[:2500]
                
        except Exception as e:
            return f"Unable to fetch live content from website: {str(e)}"
