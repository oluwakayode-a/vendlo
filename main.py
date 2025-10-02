import asyncio
from typing import Dict, List
import os
from google import genai
from ddgs import DDGS

from src.lead_enricher import compile_leads, enrich_lead_with_apollo
from src.reports import generate_pdf_report
from src.scrapers import scrape_linkedin
from dotenv import load_dotenv

load_dotenv()

def load_config() -> Dict:
    """Load API keys and configuration from environment variables"""
    return {
        'gemini_api_key': os.getenv('GEMINI_API_KEY', ''),
        'apollo_api_key': os.getenv('APOLLO_API_KEY', ''),
        'browserless_api_key': os.getenv('BROWSERLESS_API_KEY', ''),
        'browserless_url': os.getenv('BROWSERLESS_URL', 'wss://chrome.browserless.io'),
    }


def generate_keywords_with_gemini(domain: str) -> List[str]:
    """
    Generate strategic search keywords using Google Gemini API
    
    Args:
        domain: The target domain name
        
    Returns:
        List of generated keywords
    """
    if not load_config().get('gemini_api_key'):
        raise NotImplementedError("Gemini API key is required for keyword generation.")
    
    try:
        client = genai.Client()
        model = 'gemini-2.5-flash'
        
        prompt = f"""
        Generate 10 strategic search keywords for finding business leads related to the domain: {domain}
        
        Focus on:
        1. C-level executives (CEO, CTO, CMO, CFO)
        2. Decision makers and managers
        3. Company-specific searches
        4. Industry-relevant terms
        
        Format: Return only the keywords, one per line, no numbering or extra text.
        """
        
        response = client.models.generate_content(
            model=model, 
            contents=prompt
        )
        keywords = [k.strip() for k in response.text.strip().split('\n') if k.strip()]
        
        print(f"✓ Generated {len(keywords)} keywords using Gemini")
        return keywords[:10]
        
    except Exception as e:
        print(f"Error with Gemini API: {e}")
        pass


async def ddgs_search(keywords, max_results: int = 10):
    """
    Search DuckDuckGo (via ddgs) for a list of keywords and return structured results.

    Args:
        keywords: List[str] of search queries/keywords
        max_results: maximum number of total results to return

    Returns:
        List[Dict] where each dict has keys: url, title, snippet, keyword
    """
    results = []

    # DDGS is blocking; run in a thread to avoid blocking the event loop
    def _search_for_keyword(keyword, remaining):
        hits = []
        try:
            with DDGS() as ddgs:
                for r in ddgs.text(keyword, max_results=remaining):
                    # ddgs returns dicts which normally include 'href', 'title', 'body'
                    hits.append({
                        'url': r.get('href'),
                        'title': r.get('title', '') or '',
                        'snippet': r.get('body', '') or '',
                        'keyword': keyword
                    })
        except Exception:
            return []
        return hits

    # Iterate keywords and collect results until max_results reached
    for kw in keywords:
        remaining = max_results - len(results)
        if remaining <= 0:
            break
        hits = await asyncio.to_thread(_search_for_keyword, kw, remaining)
        for h in hits:
            if len(results) >= max_results:
                break
            results.append(h)

    print(f"✓ Found {len(results)} DuckDuckGo results")
    return results


async def main():
    """Main execution function"""
    print("=" * 60)
    print("LEAD GENERATION & PDF REPORT SYSTEM")
    print("=" * 60)
    print()
    
    domain = input("Enter domain name: ").strip()
    if not domain:
        print("Error: Domain name is required")
        return
    
    print(f"\nTarget Domain: {domain}\n")
    
    config = load_config()
    
    print("Generating search keywords...")
    keywords = generate_keywords_with_gemini(domain)
    print(f"   Keywords: {', '.join(keywords)}\n")
    
    print("Searching for leads...")
    
    browserless_config = {
        'browserless_url': config['browserless_url'],
        'browserless_api_key': config['browserless_api_key']
    }
    
    duckduckgo_results = await ddgs_search(keywords)
    linkedin_results = await scrape_linkedin(keywords, browserless_config)
    
    print("\n💎 Enriching leads with Apollo.io...")
    apollo_leads = enrich_lead_with_apollo(domain, config['apollo_api_key'])
    
    print("\n📊 Compiling report data...")
    report_data = compile_leads(
        duckduckgo_results,
        linkedin_results,
        apollo_leads,
        domain,
        keywords
    )
    
    print("\n📄 Generating PDF report...")
    output_folder = "./reports"
    pdf_path = await generate_pdf_report(report_data, output_folder, browserless_config)
    
    print("\n" + "=" * 60)
    print("✅ REPORT GENERATION COMPLETE")
    print("=" * 60)
    print(f"📁 Report saved to: {pdf_path}")
    print(f"📈 Total leads found: {report_data.total_leads}")
    print(f"   - Corporate: {len(report_data.corporate_leads)}")
    print(f"   - Social Media: {len(report_data.social_leads)}")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())