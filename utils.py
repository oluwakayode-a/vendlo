#!/usr/bin/env python3
"""
Lead Report Generator
A professional lead generation tool that creates PDF reports for given domains.

Author: Lead Generation System
Version: 1.0.0
"""

import os
import sys
import json
import asyncio
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse
import re

# Third-party imports
import requests
from playwright.async_api import async_playwright
from google import genai
from weasyprint import HTML, CSS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('lead_generator.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class Config:
    """Configuration management class"""
    
    def __init__(self):
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        self.apollo_api_key = os.getenv('APOLLO_API_KEY')
        self.browserless_api_key = os.getenv('BROWSERLESS_API_KEY')
        
        # Validate required API keys
        missing_keys = []
        if not self.gemini_api_key:
            missing_keys.append('GEMINI_API_KEY')
        if not self.apollo_api_key:
            missing_keys.append('APOLLO_API_KEY')
        if not self.browserless_api_key:
            missing_keys.append('BROWSERLESS_API_KEY')
            
        if missing_keys:
            raise ValueError(f"Missing required API keys: {', '.join(missing_keys)}")
        
        # Configure Gemini
        genai.configure(api_key=self.gemini_api_key)
        
        # URLs and endpoints
        self.apollo_base_url = "https://api.apollo.io/v1"
        self.browserless_url = f"wss://chrome.browserless.io?token={self.browserless_api_key}"

class KeywordGenerator:
    """Generates strategic search keywords using Google Gemini Pro"""
    
    def __init__(self, config: Config):
        self.config = config
        self.model = genai.GenerativeModel('gemini-pro')
    
    async def generate_keywords(self, domain: str, company_info: str = "") -> List[str]:
        """Generate strategic keywords for lead generation"""
        try:
            prompt = f"""
            As a lead generation expert, generate 15-20 strategic search keywords for finding potential leads for the domain: {domain}
            
            Additional company context: {company_info}
            
            Focus on:
            1. Industry-specific terms
            2. Job titles and roles that would be decision makers
            3. Company types that would need their services
            4. Pain points and challenges
            5. Technology and solution keywords
            
            Return only the keywords, one per line, without numbering or bullet points.
            Make them specific and actionable for B2B lead generation.
            """
            
            response = await asyncio.to_thread(self.model.generate_content, prompt)
            keywords = [line.strip() for line in response.text.split('\n') if line.strip()]
            
            logger.info(f"Generated {len(keywords)} keywords for {domain}")
            return keywords[:20]  # Limit to 20 keywords
            
        except Exception as e:
            logger.error(f"Error generating keywords: {str(e)}")
            # Fallback keywords
            return [
                f"{domain} competitors",
                f"{domain} industry",
                "CEO contact information",
                "CTO contact details",
                "business development manager",
                "procurement manager",
                "technology director"
            ]

class WebScraper:
    """Handles web scraping using Playwright and Browserless.io"""
    
    def __init__(self, config: Config):
        self.config = config
    
    async def scrape_google_results(self, keywords: List[str], max_results: int = 50) -> List[Dict]:
        """Scrape Google search results for given keywords"""
        results = []
        
        async with async_playwright() as p:
            try:
                # Connect to Browserless.io
                browser = await p.chromium.connect_over_cdp(self.config.browserless_url)
                context = await browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                )
                
                page = await context.new_page()
                
                for keyword in keywords[:10]:  # Limit to avoid rate limiting
                    try:
                        search_url = f"https://www.google.com/search?q={keyword.replace(' ', '+')}"
                        await page.goto(search_url, wait_until='networkidle')
                        await asyncio.sleep(2)  # Rate limiting
                        
                        # Extract search results
                        search_results = await page.query_selector_all('div.g')
                        
                        for result in search_results[:5]:  # Top 5 results per keyword
                            try:
                                title_elem = await result.query_selector('h3')
                                link_elem = await result.query_selector('a')
                                snippet_elem = await result.query_selector('.VwiC3b')
                                
                                if title_elem and link_elem:
                                    title = await title_elem.inner_text()
                                    url = await link_elem.get_attribute('href')
                                    snippet = await snippet_elem.inner_text() if snippet_elem else ""
                                    
                                    # Extract domain from URL
                                    domain = urlparse(url).netloc if url else ""
                                    
                                    if domain and not domain.endswith('google.com'):
                                        results.append({
                                            'title': title,
                                            'url': url,
                                            'domain': domain,
                                            'snippet': snippet,
                                            'keyword': keyword,
                                            'source': 'google'
                                        })
                                        
                            except Exception as e:
                                logger.warning(f"Error parsing search result: {str(e)}")
                                continue
                                
                    except Exception as e:
                        logger.warning(f"Error searching for keyword '{keyword}': {str(e)}")
                        continue
                
                await browser.close()
                
            except Exception as e:
                logger.error(f"Browser connection error: {str(e)}")
                return []
        
        logger.info(f"Scraped {len(results)} Google results")
        return results[:max_results]
    
    async def scrape_linkedin_profiles(self, keywords: List[str], max_results: int = 30) -> List[Dict]:
        """Scrape LinkedIn for professional profiles"""
        results = []
        
        async with async_playwright() as p:
            try:
                browser = await p.chromium.connect_over_cdp(self.config.browserless_url)
                context = await browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                )
                page = await context.new_page()
                
                for keyword in keywords[:5]:  # Limit LinkedIn searches
                    try:
                        # LinkedIn search URL
                        search_url = f"https://www.linkedin.com/search/results/people/?keywords={keyword.replace(' ', '%20')}"
                        await page.goto(search_url, wait_until='networkidle')
                        await asyncio.sleep(3)
                        
                        # Extract profile information (limited due to LinkedIn's restrictions)
                        profile_cards = await page.query_selector_all('.entity-result__item')
                        
                        for card in profile_cards[:6]:  # Top 6 per keyword
                            try:
                                name_elem = await card.query_selector('.entity-result__title-text a')
                                title_elem = await card.query_selector('.entity-result__primary-subtitle')
                                location_elem = await card.query_selector('.entity-result__secondary-subtitle')
                                
                                if name_elem:
                                    name = await name_elem.inner_text()
                                    profile_url = await name_elem.get_attribute('href')
                                    title = await title_elem.inner_text() if title_elem else ""
                                    location = await location_elem.inner_text() if location_elem else ""
                                    
                                    results.append({
                                        'name': name.strip(),
                                        'title': title.strip(),
                                        'location': location.strip(),
                                        'profile_url': profile_url,
                                        'keyword': keyword,
                                        'source': 'linkedin'
                                    })
                                    
                            except Exception as e:
                                logger.warning(f"Error parsing LinkedIn profile: {str(e)}")
                                continue
                                
                    except Exception as e:
                        logger.warning(f"Error searching LinkedIn for '{keyword}': {str(e)}")
                        continue
                
                await browser.close()
                
            except Exception as e:
                logger.error(f"LinkedIn scraping error: {str(e)}")
                return []
        
        logger.info(f"Scraped {len(results)} LinkedIn profiles")
        return results[:max_results]

class ApolloEnricher:
    """Enriches leads using Apollo.io API"""
    
    def __init__(self, config: Config):
        self.config = config
        self.base_url = config.apollo_base_url
        self.headers = {
            'Content-Type': 'application/json',
            'Cache-Control': 'no-cache',
            'X-Api-Key': config.apollo_api_key
        }
    
    async def enrich_company(self, domain: str) -> Dict:
        """Enrich company information using Apollo API"""
        try:
            url = f"{self.base_url}/organizations/enrich"
            params = {'domain': domain}
            
            response = await asyncio.to_thread(
                requests.get, url, headers=self.headers, params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('organization'):
                    org = data['organization']
                    return {
                        'name': org.get('name', ''),
                        'domain': org.get('website_url', domain),
                        'industry': org.get('industry', ''),
                        'employee_count': org.get('estimated_num_employees', 0),
                        'location': f"{org.get('city', '')}, {org.get('state', '')}".strip(', '),
                        'description': org.get('short_description', ''),
                        'revenue': org.get('estimated_annual_revenue', ''),
                        'founded_year': org.get('founded_year', ''),
                        'technologies': org.get('technologies', [])
                    }
            else:
                logger.warning(f"Apollo API error for {domain}: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error enriching company {domain}: {str(e)}")
        
        return {}
    
    async def find_contacts(self, domain: str, titles: List[str] = None) -> List[Dict]:
        """Find C-level contacts for a domain using Apollo API"""
        if not titles:
            titles = ['CEO', 'CTO', 'CFO', 'CMO', 'VP', 'Director', 'Manager']
        
        contacts = []
        
        try:
            url = f"{self.base_url}/mixed_people/search"
            
            # Build person titles query
            person_titles = []
            for title in titles:
                person_titles.extend([title, f"Chief {title}", f"{title} Officer"])
            
            payload = {
                'q_organization_domains': domain,
                'person_titles': person_titles[:10],  # Limit to avoid API limits
                'page': 1,
                'per_page': 25
            }
            
            response = await asyncio.to_thread(
                requests.post, url, headers=self.headers, json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                people = data.get('people', [])
                
                for person in people:
                    contact = {
                        'name': f"{person.get('first_name', '')} {person.get('last_name', '')}".strip(),
                        'title': person.get('title', ''),
                        'email': person.get('email', ''),
                        'linkedin_url': person.get('linkedin_url', ''),
                        'company': person.get('organization', {}).get('name', ''),
                        'location': f"{person.get('city', '')}, {person.get('state', '')}".strip(', '),
                        'seniority': person.get('seniority', ''),
                        'phone': person.get('phone_numbers', [{}])[0].get('sanitized_number', '') if person.get('phone_numbers') else ''
                    }
                    contacts.append(contact)
            else:
                logger.warning(f"Apollo contacts API error for {domain}: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error finding contacts for {domain}: {str(e)}")
        
        return contacts

class PDFGenerator:
    """Generates professional PDF reports using WeasyPrint"""
    
    def __init__(self):
        self.output_dir = Path("reports")
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_html_template(self, data: Dict) -> str:
        """Generate HTML template for the PDF report"""
        
        domain = data.get('domain', 'Unknown')
        timestamp = datetime.now().strftime("%B %d, %Y at %I:%M %p")
        
        # Corporate leads section
        corporate_leads_html = ""
        corporate_leads = data.get('corporate_leads', [])
        
        if corporate_leads:
            corporate_leads_html = "<h2>Corporate Leads</h2>"
            for lead in corporate_leads:
                contacts_html = ""
                if lead.get('contacts'):
                    contacts_html = "<h4>Key Contacts:</h4><ul>"
                    for contact in lead['contacts']:
                        email_link = f"<a href='mailto:{contact['email']}'>{contact['email']}</a>" if contact.get('email') else 'N/A'
                        contacts_html += f"""
                        <li>
                            <strong>{contact['name']}</strong> - {contact['title']}<br>
                            Email: {email_link}<br>
                            {f"Phone: {contact['phone']}<br>" if contact.get('phone') else ''}
                            {f"Location: {contact['location']}<br>" if contact.get('location') else ''}
                        </li>
                        """
                    contacts_html += "</ul>"
                
                corporate_leads_html += f"""
                <div class="lead-card">
                    <h3>{lead['name']}</h3>
                    <p><strong>Domain:</strong> <a href="http://{lead['domain']}" target="_blank">{lead['domain']}</a></p>
                    <p><strong>Industry:</strong> {lead.get('industry', 'N/A')}</p>
                    <p><strong>Employees:</strong> {lead.get('employee_count', 'N/A')}</p>
                    <p><strong>Location:</strong> {lead.get('location', 'N/A')}</p>
                    {f"<p><strong>Description:</strong> {lead['description']}</p>" if lead.get('description') else ''}
                    {contacts_html}
                </div>
                """
        
        # Social media leads section
        social_leads_html = ""
        social_leads = data.get('social_leads', [])
        
        if social_leads:
            social_leads_html = "<h2>Social Media Leads</h2>"
            for lead in social_leads:
                profile_link = f"<a href='{lead['profile_url']}' target='_blank'>View Profile</a>" if lead.get('profile_url') else ''
                social_leads_html += f"""
                <div class="lead-card">
                    <h3>{lead['name']}</h3>
                    <p><strong>Title:</strong> {lead.get('title', 'N/A')}</p>
                    <p><strong>Location:</strong> {lead.get('location', 'N/A')}</p>
                    <p><strong>Source Keyword:</strong> {lead.get('keyword', 'N/A')}</p>
                    {f"<p>{profile_link}</p>" if profile_link else ''}
                </div>
                """
        
        # Keywords section
        keywords_html = ""
        if data.get('keywords'):
            keywords_html = f"<p><strong>Search Keywords Used:</strong> {', '.join(data['keywords'])}</p>"
        
        html_template = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Lead Report - {domain}</title>
            <style>
                @page {{
                    margin: 1in;
                    @bottom-right {{
                        content: "Page " counter(page) " of " counter(pages);
                        font-size: 10px;
                        color: #666;
                    }}
                }}
                
                body {{
                    font-family: 'Arial', sans-serif;
                    line-height: 1.6;
                    color: #333;
                    margin: 0;
                    padding: 0;
                }}
                
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 2rem;
                    text-align: center;
                    margin-bottom: 2rem;
                }}
                
                .header h1 {{
                    margin: 0;
                    font-size: 2.5rem;
                    font-weight: 300;
                }}
                
                .header p {{
                    margin: 0.5rem 0 0 0;
                    font-size: 1.1rem;
                    opacity: 0.9;
                }}
                
                .summary {{
                    background: #f8f9fa;
                    padding: 1.5rem;
                    border-left: 4px solid #667eea;
                    margin-bottom: 2rem;
                }}
                
                .summary h2 {{
                    color: #667eea;
                    margin-top: 0;
                }}
                
                h2 {{
                    color: #667eea;
                    border-bottom: 2px solid #e9ecef;
                    padding-bottom: 0.5rem;
                    margin-top: 2rem;
                }}
                
                .lead-card {{
                    background: white;
                    border: 1px solid #e9ecef;
                    border-radius: 8px;
                    padding: 1.5rem;
                    margin-bottom: 1.5rem;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                
                .lead-card h3 {{
                    color: #495057;
                    margin-top: 0;
                    margin-bottom: 1rem;
                    font-size: 1.3rem;
                }}
                
                .lead-card p {{
                    margin: 0.5rem 0;
                }}
                
                .lead-card ul {{
                    margin: 0.5rem 0;
                    padding-left: 1.5rem;
                }}
                
                .lead-card li {{
                    margin-bottom: 0.8rem;
                    line-height: 1.4;
                }}
                
                a {{
                    color: #667eea;
                    text-decoration: none;
                }}
                
                a:hover {{
                    text-decoration: underline;
                }}
                
                .footer {{
                    margin-top: 3rem;
                    padding-top: 2rem;
                    border-top: 1px solid #e9ecef;
                    text-align: center;
                    color: #6c757d;
                    font-size: 0.9rem;
                }}
                
                .stats {{
                    display: flex;
                    justify-content: space-around;
                    margin: 1rem 0;
                }}
                
                .stat-item {{
                    text-align: center;
                }}
                
                .stat-number {{
                    font-size: 2rem;
                    font-weight: bold;
                    color: #667eea;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Lead Generation Report</h1>
                <p>Domain: {domain}</p>
                <p>Generated on {timestamp}</p>
            </div>
            
            <div class="summary">
                <h2>Executive Summary</h2>
                <div class="stats">
                    <div class="stat-item">
                        <div class="stat-number">{len(corporate_leads)}</div>
                        <div>Corporate Leads</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">{len(social_leads)}</div>
                        <div>Social Leads</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">{sum(len(lead.get('contacts', [])) for lead in corporate_leads)}</div>
                        <div>Contact Details</div>
                    </div>
                </div>
                {keywords_html}
            </div>
            
            {corporate_leads_html}
            {social_leads_html}
            
            <div class="footer">
                <p>This report was generated by the Lead Generation System</p>
                <p>For questions or support, please contact your system administrator</p>
            </div>
        </body>
        </html>
        """
        
        return html_template
    
    def generate_pdf(self, data: Dict, filename: str = None) -> str:
        """Generate PDF from data"""
        if not filename:
            domain = data.get('domain', 'report')
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"lead_report_{domain}_{timestamp}.pdf"
        
        filepath = self.output_dir / filename
        
        try:
            html_content = self.generate_html_template(data)
            HTML(string=html_content).write_pdf(filepath)
            
            logger.info(f"PDF report generated successfully: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error generating PDF: {str(e)}")
            raise

class LeadGenerator:
    """Main lead generation orchestrator"""
    
    def __init__(self):
        self.config = Config()
        self.keyword_generator = KeywordGenerator(self.config)
        self.scraper = WebScraper(self.config)
        self.apollo_enricher = ApolloEnricher(self.config)
        self.pdf_generator = PDFGenerator()
    
    async def generate_report(self, domain: str) -> str:
        """Generate complete lead report for domain"""
        logger.info(f"Starting lead generation for domain: {domain}")
        
        try:
            # Step 1: Generate keywords
            logger.info("Generating strategic keywords...")
            keywords = await self.keyword_generator.generate_keywords(domain)
            
            # Step 2: Scrape Google and LinkedIn
            logger.info("Scraping Google results...")
            google_results = await self.scraper.scrape_google_results(keywords)
            
            logger.info("Scraping LinkedIn profiles...")
            linkedin_results = await self.scraper.scrape_linkedin_profiles(keywords)
            
            # Step 3: Extract unique domains from results
            unique_domains = set()
            for result in google_results:
                if result.get('domain') and not any(
                    excluded in result['domain'].lower() 
                    for excluded in ['google.com', 'linkedin.com', 'facebook.com', 'twitter.com']
                ):
                    unique_domains.add(result['domain'])
            
            # Step 4: Enrich corporate data with Apollo
            logger.info("Enriching corporate leads with Apollo.io...")
            corporate_leads = []
            
            for corp_domain in list(unique_domains)[:20]:  # Limit to avoid API limits
                company_data = await self.apollo_enricher.enrich_company(corp_domain)
                if company_data.get('name'):
                    contacts = await self.apollo_enricher.find_contacts(corp_domain)
                    company_data['contacts'] = contacts
                    corporate_leads.append(company_data)
                
                await asyncio.sleep(0.5)  # Rate limiting
            
            # Step 5: Process social media leads
            social_leads = []
            for result in linkedin_results:
                if result.get('name'):
                    social_leads.append(result)
            
            # Step 6: Compile data
            report_data = {
                'domain': domain,
                'keywords': keywords,
                'corporate_leads': corporate_leads,
                'social_leads': social_leads,
                'generated_at': datetime.now().isoformat()
            }
            
            # Step 7: Generate PDF
            logger.info("Generating PDF report...")
            pdf_path = self.pdf_generator.generate_pdf(report_data)
            
            logger.info(f"Lead generation completed successfully! Report saved to: {pdf_path}")
            return pdf_path
            
        except Exception as e:
            logger.error(f"Error in lead generation process: {str(e)}")
            raise

def main():
    """Main function to run the lead generator"""
    print("=" * 60)
    print("             PROFESSIONAL LEAD GENERATOR")
    print("=" * 60)
    print()
    
    # Get domain input
    while True:
        domain = input("Enter the target domain name (e.g., example.com): ").strip()
        if domain:
            # Remove protocol if provided
            domain = domain.replace('http://', '').replace('https://', '').replace('www.', '')
            break
        print("Please enter a valid domain name.")
    
    print(f"\nStarting lead generation for: {domain}")
    print("This may take several minutes...")
    print("-" * 60)
    
    try:
        # Initialize and run lead generator
        generator = LeadGenerator()
        pdf_path = asyncio.run(generator.generate_report(domain))
        
        print("\n" + "=" * 60)
        print("SUCCESS! Lead generation completed.")
        print(f"Report saved to: {pdf_path}")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\nProcess interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        print("Please check your API keys and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()