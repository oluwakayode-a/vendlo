from typing import Dict
from jinja2 import Template
from playwright.async_api import async_playwright
import os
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


def create_html_template() -> str:
    """Create HTML template for PDF report"""
    return """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        @page {
            size: A4;
            margin: 2cm;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        
        .header h1 {
            margin: 0;
            font-size: 36px;
            font-weight: 700;
        }
        
        .header p {
            margin: 10px 0 0 0;
            font-size: 18px;
            opacity: 0.9;
        }
        
        .meta-info {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 30px;
            border-left: 4px solid #667eea;
        }
        
        .meta-info h3 {
            margin-top: 0;
            color: #667eea;
        }
        
        .section {
            margin-bottom: 40px;
        }
        
        .section h2 {
            color: #667eea;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }
        
        .lead-card {
            background: white;
            border: 1px solid #e1e4e8;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 15px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .lead-card h3 {
            margin: 0 0 10px 0;
            color: #2c3e50;
            font-size: 20px;
        }
        
        .lead-card .title {
            color: #667eea;
            font-weight: 600;
            margin-bottom: 8px;
        }
        
        .lead-card .company {
            color: #666;
            font-style: italic;
            margin-bottom: 10px;
        }
        
        .lead-card .contact-info {
            font-size: 14px;
            color: #555;
        }
        
        .lead-card .contact-info a {
            color: #667eea;
            text-decoration: none;
        }
        
        .keywords {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 15px;
        }
        
        .keyword-tag {
            background: #667eea;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 14px;
        }
        
        .summary {
            background: #e8f4f8;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            font-size: 18px;
            font-weight: 600;
            color: #2c3e50;
        }
        
        .footer {
            text-align: center;
            margin-top: 50px;
            padding-top: 20px;
            border-top: 2px solid #e1e4e8;
            color: #666;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>Lead Generation Report</h1>
        <p>{{ domain }}</p>
    </div>
    
    <div class="meta-info">
        <h3>Report Details</h3>
        <p><strong>Generated:</strong> {{ generated_date }}</p>
        <p><strong>Total Leads Found:</strong> {{ total_leads }}</p>
        <p><strong>Keywords Used:</strong></p>
        <div class="keywords">
            {% for keyword in keywords_used %}
            <span class="keyword-tag">{{ keyword }}</span>
            {% endfor %}
        </div>
    </div>
    
    {% if corporate_leads %}
    <div class="section">
        <h2>Corporate Leads ({{ corporate_leads|length }})</h2>
        {% for lead in corporate_leads %}
        <div class="lead-card">
            <h3>{{ lead.name }}</h3>
            <div class="title">{{ lead.title }}</div>
            <div class="company">{{ lead.company }}</div>
            <div class="contact-info">
                {% if lead.email %}
                <p><strong>Email:</strong> {{ lead.email }}</p>
                {% endif %}
                {% if lead.linkedin_url %}
                <p><strong>LinkedIn:</strong> <a href="{{ lead.linkedin_url }}">View Profile</a></p>
                {% endif %}
                <p><strong>Source:</strong> {{ lead.source }}</p>
            </div>
        </div>
        {% endfor %}
    </div>
    {% endif %}
    
    {% if social_leads %}
    <div class="section">
        <h2>Social Media Leads ({{ social_leads|length }})</h2>
        {% for lead in social_leads %}
        <div class="lead-card">
            <h3>{{ lead.name }}</h3>
            <div class="title">{{ lead.title }}</div>
            <div class="company">{{ lead.company }}</div>
            <div class="contact-info">
                {% if lead.linkedin_url %}
                <p><strong>LinkedIn:</strong> <a href="{{ lead.linkedin_url }}">View Profile</a></p>
                {% endif %}
                <p><strong>Source:</strong> {{ lead.source }}</p>
            </div>
        </div>
        {% endfor %}
    </div>
    {% endif %}
    
    <div class="footer">
        <p>This report was automatically generated using AI-powered lead generation tools.</p>
        <p>© 2025 Lead Generation System</p>
    </div>
</body>
</html>
    """

async def generate_pdf_report(report_data: ReportData, output_folder: str, browserless_config: Dict) -> str:
    """
    Generate PDF report using Playwright and Jinja2 template
    
    Args:
        report_data: Compiled report data
        output_folder: Folder to save PDF
        browserless_config: Browserless configuration
        
    Returns:
        Path to generated PDF file
    """
    # Create output folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)
    
    # Prepare template data
    template_data = {
        'domain': report_data.domain,
        'generated_date': report_data.generated_date,
        'total_leads': report_data.total_leads,
        'keywords_used': report_data.keywords_used,
        'corporate_leads': [asdict(lead) for lead in report_data.corporate_leads],
        'social_leads': [asdict(lead) for lead in report_data.social_leads],
    }
    
    # Render HTML template
    template = Template(create_html_template())
    html_content = template.render(**template_data)
    
    # Generate PDF using Playwright
    try:
        async with async_playwright() as p:
            ws_endpoint = f"{browserless_config['browserless_url']}?token={browserless_config['browserless_api_key']}"
            
            browser = await p.chromium.connect_over_cdp(ws_endpoint)
            page = await browser.new_page()
            
            # Set HTML content
            await page.set_content(html_content, wait_until='networkidle')
            
            # Generate PDF
            pdf_filename = f"Report-{report_data.domain.replace('.', '_')}.pdf"
            pdf_path = os.path.join(output_folder, pdf_filename)
            
            await page.pdf(
                path=pdf_path,
                format='A4',
                print_background=True,
                margin={'top': '20px', 'right': '20px', 'bottom': '20px', 'left': '20px'}
            )
            
            await browser.close()
            
        print(f"✓ PDF report generated: {pdf_path}")
        return pdf_path
        
    except Exception as e:
        print(f"Error generating PDF: {e}")
        # Fallback: Save HTML file
        html_path = os.path.join(output_folder, f"Report-{report_data.domain.replace('.', '_')}.html")
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"✓ HTML report saved as fallback: {html_path}")
        return html_path