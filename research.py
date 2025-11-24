"""
Research Module - Handles web scraping and information gathering from multiple sources
"""

import os
import re
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from urllib.parse import urlparse
import time


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}


def serpapi_search(query: str, api_key: Optional[str] = None, num: int = 5) -> List[Dict]:
    """Use SerpAPI to get search results. Requires SERPAPI_API_KEY."""
    api_key = api_key or os.environ.get('SERPAPI_API_KEY')
    if not api_key:
        return []
    
    try:
        params = {
            'q': query,
            'engine': 'google',
            'num': num,
            'api_key': api_key,
        }
        r = requests.get('https://serpapi.com/search', params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
        results = []
        for res in data.get('organic_results', [])[:num]:
            url = res.get('link') or res.get('url')
            if url:
                results.append({
                    'title': res.get('title', 'Untitled'),
                    'link': url,
                    'snippet': res.get('snippet', '')
                })
        return results
    except Exception as e:
        print(f"SerpAPI error: {e}")
        return []


def duckduckgo_search(query: str, num: int = 5) -> List[Dict]:
    """
    Fallback search using DuckDuckGo (no API key required).
    Note: This is a simple implementation and may not be as reliable as SerpAPI.
    """
    try:
        # DuckDuckGo HTML search
        url = "https://html.duckduckgo.com/html/"
        params = {'q': query}
        r = requests.get(url, params=params, headers=HEADERS, timeout=10)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, 'html.parser')
        
        results = []
        for result in soup.find_all('div', class_='result', limit=num):
            title_elem = result.find('a', class_='result__a')
            snippet_elem = result.find('a', class_='result__snippet')
            
            if title_elem:
                results.append({
                    'title': title_elem.get_text(strip=True),
                    'link': title_elem.get('href', ''),
                    'snippet': snippet_elem.get_text(strip=True) if snippet_elem else ''
                })
        
        return results[:num]
    except Exception as e:
        print(f"DuckDuckGo search error: {e}")
        return []


def simple_search_stub(company_name: str, num: int = 5) -> List[Dict]:
    """
    Safe stub for demo purposes when no search API is available.
    Generates plausible URLs based on company name.
    """
    # Clean company name for domain
    domain_base = re.sub(r'[^\w\s]', '', company_name.lower())
    domain_base = re.sub(r'\s+', '', domain_base)
    
    common_paths = [
        ('', 'Official Website'),
        ('/about', 'About Us'),
        ('/company', 'Company Information'),
        ('/careers', 'Careers'),
        ('/news', 'News & Press'),
        ('/investors', 'Investor Relations'),
    ]
    
    results = []
    for path, title in common_paths[:num]:
        results.append({
            'title': f'{company_name} - {title}',
            'link': f'https://www.{domain_base}.com{path}',
            'snippet': f'Information about {company_name}'
        })
    
    return results


def fetch_text_from_url(url: str, max_chars: int = 30000, timeout: int = 10) -> str:
    """
    Fetch and extract visible text from a URL.
    Returns first max_chars characters of clean text.
    """
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, 'html.parser')
        
        # Remove scripts, styles, and other non-content elements
        for element in soup(['script', 'style', 'noscript', 'nav', 'footer', 'header', 'aside']):
            element.decompose()
        
        # Try to find main content area
        main_content = soup.find('main') or soup.find('article') or soup.find('div', class_=re.compile(r'content|main|article', re.I))
        
        if main_content:
            text = ' '.join(main_content.stripped_strings)
        else:
            text = ' '.join(soup.stripped_strings)
        
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text[:max_chars]
    except requests.exceptions.Timeout:
        return f"[Timeout: Could not fetch {url} within {timeout} seconds]"
    except requests.exceptions.RequestException as e:
        return f"[Error fetching {url}: {str(e)}]"
    except Exception as e:
        return f"[Unexpected error fetching {url}: {str(e)}]"


def search_company_info(company_name: str, use_serpapi: bool = True, num_sources: int = 5) -> List[Dict]:
    """
    Search for company information from multiple sources.
    Returns list of search results with title, link, and snippet.
    """
    query = f"{company_name} company overview business"
    
    results = []
    
    # Try SerpAPI first if available
    if use_serpapi:
        results = serpapi_search(query, num=num_sources)
    
    # Fallback to DuckDuckGo
    if not results:
        results = duckduckgo_search(query, num=num_sources)
    
    # Final fallback to stub
    if not results:
        results = simple_search_stub(company_name, num=num_sources)
    
    return results


def summarize_content(title: str, text: str, openai_client=None) -> str:
    """
    Summarize content using OpenAI or return a simple summary.
    """
    if not openai_client or not text or text.startswith('['):
        # Fallback: return first 500 chars
        return text[:500] + "..." if len(text) > 500 else text
    
    try:
        prompt = f"""You are an expert researcher. Summarize the following content about {title}.

Provide:
- 3-4 key bullet points of important information
- 1 potential open question or area of uncertainty

Content (first 4000 characters):
{text[:4000]}

Format as concise bullet points."""

        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You produce concise research summaries for account plans."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=400
        )
        
        return response.choices[0].message.content.strip()
    except Exception as e:
        # Fallback
        return f"Summary: {text[:300]}..." if len(text) > 300 else text


def research_company(company_name: str, openai_client=None, num_sources: int = 5, 
                     use_serpapi: bool = True, progress_callback=None) -> List[Dict]:
    """
    Complete research workflow: search, fetch, and summarize.
    
    Args:
        company_name: Name of company to research
        openai_client: OpenAI client for summarization
        num_sources: Number of sources to fetch
        use_serpapi: Whether to use SerpAPI
        progress_callback: Optional callback function(status, message) for progress updates
    
    Returns:
        List of research results with title, link, summary, raw_text
    """
    if progress_callback:
        progress_callback("searching", f"Searching for information about {company_name}...")
    
    # Search for sources
    search_results = search_company_info(company_name, use_serpapi, num_sources)
    
    if not search_results:
        if progress_callback:
            progress_callback("error", "No search results found. Using fallback sources.")
        search_results = simple_search_stub(company_name, num_sources)
    
    research_results = []
    
    # Fetch and summarize each source
    for i, result in enumerate(search_results):
        if progress_callback:
            progress_callback("fetching", f"Fetching content from: {result['title']} ({i+1}/{len(search_results)})")
        
        # Fetch content
        raw_text = fetch_text_from_url(result['link'])
        
        if progress_callback:
            progress_callback("summarizing", f"Summarizing: {result['title']}")
        
        # Summarize
        summary = summarize_content(result['title'], raw_text, openai_client)
        
        research_results.append({
            'title': result['title'],
            'link': result['link'],
            'summary': summary,
            'raw_text': raw_text,
            'snippet': result.get('snippet', '')
        })
        
        # Small delay to be respectful
        time.sleep(0.5)
    
    if progress_callback:
        progress_callback("complete", f"Research complete. Found {len(research_results)} sources.")
    
    return research_results
