from datetime import datetime
from typing import Dict, List
import requests
from dataclasses import dataclass, asdict
from typing import List, Optional

@dataclass
class Lead:
    name: str
    title: str
    company: str
    email: Optional[str] = None
    linkedin_url: Optional[str] = None
    source: str = ""
    category: str = "Corporate"

@dataclass
class ReportData:
    domain: str
    generated_date: str
    corporate_leads: List[Lead]
    social_leads: List[Lead]
    keywords_used: List[str]
    total_leads: int

def enrich_lead_with_apollo(company_domain: str, api_key: str) -> List[Lead]:
    """
    Enrich lead data using Apollo.io API
    
    Args:
        company_domain: Domain of the company
        api_key: Apollo.io API key
        
    Returns:
        List of enriched leads
    """
    if not api_key:
        print("Warning: No Apollo API key found. Skipping enrichment.")
        return []
    
    leads = []
    
    try:
        # Apollo.io People Search API endpoint
        url = "https://api.apollo.io/v1/mixed_people/search"
        
        headers = {
            "Cache-Control": "no-cache",
            "Content-Type": "application/json",
            "X-Api-Key": api_key
        }
        
        # Search for C-level executives
        data = {
            "q_organization_domains": company_domain,
            "person_titles": ["CEO", "CTO", "CMO", "CFO", "COO", "Founder", "President"],
            "per_page": 5
        }
        
        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code == 200:
            result = response.json()
            people = result.get('people', [])
            
            for person in people:
                lead = Lead(
                    name=person.get('name', 'N/A'),
                    title=person.get('title', 'N/A'),
                    company=person.get('organization', {}).get('name', 'N/A'),
                    email=person.get('email', None),
                    linkedin_url=person.get('linkedin_url', None),
                    source='Apollo.io',
                    category='Corporate'
                )
                leads.append(lead)
        else:
            print(f"Apollo API returned status code: {response.status_code}")
            
    except Exception as e:
        print(f"Error enriching with Apollo: {e}")
    
    print(f"✓ Enriched {len(leads)} leads from Apollo.io")
    return leads



def compile_leads(
    duckduckgo_results: List[Dict],
    linkedin_results: List[Dict],
    apollo_leads: List[Lead],
    domain: str,
    keywords: List[str]
) -> ReportData:
    """
    Compile all leads into structured report data
    
    Args:
        duckduckgo_results: Results from DuckDuckGo scraping
        linkedin_results: Results from LinkedIn scraping
        apollo_leads: Enriched leads from Apollo
        domain: Target domain
        keywords: Keywords used for search
        
    Returns:
        Compiled ReportData object
    """
    corporate_leads = []
    social_leads = []
    
    # Add Apollo leads (already enriched)
    corporate_leads.extend(apollo_leads)
    
    # Process LinkedIn results as social media leads
    for result in linkedin_results:
        lead = Lead(
            name=result.get('name', 'N/A'),
            title=result.get('title', 'N/A'),
            company=domain.split('.')[0],
            linkedin_url=result.get('linkedin_url', None),
            source='LinkedIn',
            category='Social Media'
        )
        social_leads.append(lead)
    
    # Process DuckDuckGo results as corporate leads
    for result in duckduckgo_results:
        # Extract potential company name from URL
        url = result.get('url', '')
        company_name = url.split('//')[1].split('/')[0] if '//' in url else domain
        
        lead = Lead(
            name=result.get('title', 'N/A'),
            title='Contact',
            company=company_name,
            source='DuckDuckGo',
            category='Corporate'
        )
        corporate_leads.append(lead)
    
    # Limit to 15 leads total
    corporate_leads = corporate_leads[:10]
    social_leads = social_leads[:5]
    
    report_data = ReportData(
        domain=domain,
        generated_date=datetime.now().strftime("%B %d, %Y"),
        corporate_leads=corporate_leads,
        social_leads=social_leads,
        keywords_used=keywords,
        total_leads=len(corporate_leads) + len(social_leads)
    )
    
    print(f"✓ Compiled {report_data.total_leads} total leads")
    return report_data