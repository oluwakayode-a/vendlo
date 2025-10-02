from typing import List, Dict
import os
import time
from playwright.async_api import async_playwright


async def scrape_linkedin(keywords: List[str], browserless_config: Dict, max_results: int = 7) -> List[Dict]:
    """
    Scrape LinkedIn search results using Playwright via Browserless
    
    Args:
        keywords: List of search keywords
        browserless_config: Browserless configuration
        max_results: Maximum number of results
        
    Returns:
        List of LinkedIn profiles found
    """
    results = []
    
    try:
        async with async_playwright() as p:
            # ws_endpoint = f"{browserless_config['browserless_url']}?token={browserless_config['browserless_api_key']}"
            
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context()
            page = await context.new_page()
            
            for keyword in keywords[:2]:
                try:
                    search_url = f"https://www.linkedin.com/search/results/people/?keywords={keyword.replace(' ', '%20')}"
                    await page.goto(search_url, wait_until='networkidle', timeout=15000)
                    await page.wait_for_timeout(3000)
                    
                    # Note: LinkedIn requires authentication for detailed scraping
                    # This is a basic structure - actual implementation needs login handling
                    profile_cards = await page.query_selector_all('.reusable-search__result-container')
                    
                    for card in profile_cards[:3]:
                        try:
                            name_elem = await card.query_selector('.entity-result__title-text a')
                            title_elem = await card.query_selector('.entity-result__primary-subtitle')
                            
                            if name_elem:
                                name = await name_elem.inner_text()
                                linkedin_url = await name_elem.get_attribute('href')
                                title = await title_elem.inner_text() if title_elem else ""
                                
                                results.append({
                                    'name': name.strip(),
                                    'title': title.strip(),
                                    'linkedin_url': linkedin_url,
                                    'keyword': keyword
                                })
                        except:
                            continue
                    
                    if len(results) >= max_results:
                        break
                        
                except Exception as e:
                    print(f"Error scraping LinkedIn for '{keyword}': {e}")
                    continue
            
            await browser.close()
            
    except Exception as e:
        print(f"Error with LinkedIn scraping: {e}")
    
    print(f"✓ Found {len(results)} LinkedIn profiles")
    return results