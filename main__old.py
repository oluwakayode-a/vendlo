import re
import urllib.parse
from google import genai
from dotenv import load_dotenv
from logger import logger
from playwright.async_api import async_playwright
from googleapiclient.discovery import build
import os
import random
from ddgs import DDGS
import time

load_dotenv()

BROWSERLESS_TOKEN = os.getenv('BROWSERLESS_API_KEY')
BROWSERLESS_URL = f"wss://production-sfo.browserless.io?token={os.getenv('BROWSERLESS_API_KEY')}&stealth=true&blockAds=true"
GOOGLE_SEARCH_API_KEY = os.getenv('GOOGLE_SEARCH_API_KEY')
GOOGLE_CSE_ID = os.getenv('GOOGLE_CSE_ID')


def ddgs_search(query):
    results = []

    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=10):
            results.append(r['href'])
    
    return results

def google_search(query, num_results=10):
    """
    Search Google using the Custom Search API
    Returns list of URLs
    """
    service = build("customsearch", "v1", developerKey=GOOGLE_SEARCH_API_KEY)
    
    all_results = set()
    start_index = 1
    
    while len(all_results) < num_results:
        # Google CSE returns max 10 results per request
        results_to_fetch = min(10, num_results - len(all_results))
        
        result = service.cse().list(
            q=query,
            cx=GOOGLE_CSE_ID,
            num=results_to_fetch,
            start=start_index
        ).execute()
        
        if 'items' not in result:
            break
        
        # for item in result['items']:
        #     all_results.append({
        #         'title': item.get('title'),
        #         'link': item.get('link'),
        #         'snippet': item.get('snippet')
        #     })
        
        for item in result['items']:
            all_results.add(item.get('link'))
        
        start_index += 10
        
        # Rate limiting
        time.sleep(1)
    
    return all_results


def get_proxy() -> str:
    import requests
 
    response = requests.get(
        "https://proxy.webshare.io/api/v2/proxy/list/?mode=direct&page=1&page_size=10",
        headers={"Authorization": "Token ppme1xxfpbs9qn8isc7akfd7ngexzxuc4v7cqkpo"}
    )

    random_index = random.randint(0, 9)
    
    data = response.json()["results"][random_index]

    ip = f"{data['proxy_address']}:{data['port']}"

    return ip

def is_valid_domain(domain: str):
    pattern = r"^[A-Za-z0-9-]{1,63}\.[A-Za-z]{2,6}$"

    return bool(re.match(pattern, domain))

def fetch_domain_name():
    domain = input("Enter a domain name: ")

    while not is_valid_domain(domain):
        print("Invalid domain. Please try again")
        domain = input("Enter a domain name: ")
    
    return domain


def fetch_strategic_keywords(domain: str):
    client = genai.Client()

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash', 
            contents=f"""
            Generate a strategic list of search keywords for finding both corporate and social media leads for the domain {domain}. 
            Ensure output is returned as a comma-separated list only.
            """
        )

        return response.text.split(',')
    except Exception as e:
        logger.error("Error occured")


async def __pw_google_search(search_term: str):
    search_term = urllib.parse.quote_plus(search_term)

    url = f"https://www.google.com/search?q={search_term}"

    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        page = await browser.new_page()

        await page.goto(url, wait_until="domcontentloaded")

        link = await page.locator("h3").first.evaluate("el => el.closest('a').href")
        print("Search result: ", link)

        await browser.close()

        return link


def write_to_json(data):
    import json

    with open('output.json', 'w') as f:
        json.dump(data, f)
    
    f.close()


def main():
    domain = fetch_domain_name()

    keywords = fetch_strategic_keywords(domain)

    results = []

    for k in keywords:
        result = {k: ddgs_search(k)}
        results.append(result)
    

    print(results)
    
    write_to_json(results)



if __name__ == "__main__":
    main()


