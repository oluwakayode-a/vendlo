# Professional Lead Generator

A comprehensive Python application that generates professional PDF lead reports for any given domain name. The system uses advanced AI and web scraping techniques to identify potential business leads and compile them into beautifully formatted reports.

## Features

- **AI-Powered Keyword Generation**: Uses Google Gemini Pro API to generate strategic search keywords
- **Multi-Platform Lead Sourcing**: Scrapes Google search results and LinkedIn profiles
- **Corporate Data Enrichment**: Enriches leads with C-level contact data using Apollo.io API
- **Professional PDF Reports**: Generates beautifully styled PDF reports with WeasyPrint
- **Comprehensive Lead Segmentation**: Separates Corporate and Social Media leads
- **Robust Error Handling**: Includes logging and graceful error recovery

## Technical Stack

- **Language**: Python 3.8+
- **AI/LLM**: Google Gemini Pro API
- **Lead Data**: Apollo.io API
- **Web Scraping**: Playwright + Browserless.io
- **PDF Generation**: WeasyPrint with HTML/CSS templates
- **Configuration**: Environment variables with python-dotenv

## Prerequisites

1. **Python 3.8 or higher**
2. **API Keys** (see setup instructions below):
   - Google Gemini Pro API key
   - Apollo.io API key
   - Browserless.io API token

## Installation & Setup

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd lead-generator
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Install Playwright Browsers

```bash
playwright install
```

### 4. Configure API Keys

1. Copy the `.env.template` file to `.env`:
   ```bash
   cp .env.template .env
   ```

2. Edit the `.env` file and add your API keys:

#### Getting API Keys:

**Google Gemini Pro API Key:**
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the generated key to your `.env` file

**Apollo.io API Key:**
1. Sign up/login to [Apollo.io](https://app.apollo.io/)
2. Go to Settings → Integrations → API
3. Generate a new API key
4. Copy the key to your `.env` file

**Browserless.io API Token:**
1. Sign up at [Browserless.io](https://www.browserless.io/)
2. Get your API token from the dashboard
3. Copy the token to your `.env` file

## Usage

### Basic Usage

Run the script and follow the prompts:

```bash
python lead_generator.py
```

The script will:
1. Ask for a target domain name
2. Generate strategic keywords using AI
3. Scrape Google and LinkedIn for leads
4. Enrich corporate data with Apollo.io
5. Generate a professional PDF report

### Example

```
Enter the target domain name (e.g., example.com): salesforce.com
```

The system will generate a comprehensive report with:
- Corporate leads with contact information
- Social media leads from LinkedIn
- Executive summary with statistics
- Professional formatting and styling

## Output

Reports are saved in the `reports/` directory with the format:
```
lead_report_{domain}_{timestamp}.pdf
```

Example: `lead_report_salesforce.com_20241201_143022.pdf`

## Project Structure

```
lead-generator/
├── lead_generator.py          # Main application file
├── requirements.txt           # Python dependencies
├── .env.template             # Environment variables template
├── .env                      # Your API keys (create from template)
├── README.md                 # This file
├── reports/                  # Generated PDF reports
└── lead_generator.log        # Application logs
```

## Configuration Options

The system includes several configurable parameters in the code:

- **Maximum Google Results**: 50 (adjustable in `scrape_google_results`)
- **Maximum LinkedIn Results**: 30 (adjustable in `scrape_linkedin_profiles`)
- **Keywords per Search**: 20 (adjustable in `generate_keywords`)
- **Apollo Contact Titles**: CEO, CTO, CFO, CMO, VP, Director, Manager

## Error Handling & Logging

The application includes comprehensive error handling and logging:

- All activities are logged to `lead_generator.log`
- Console output shows progress and results
- Graceful handling of API rate limits
- Fallback keywords if AI generation fails
- Retry mechanisms for network requests

## Rate Limiting & Best Practices

The system includes built-in rate limiting to respect API terms:

- **Google Searches**: 2-second delays between requests
- **LinkedIn Scraping**: 3-second delays between requests
- **Apollo.io API**: 0.5-second delays between requests
- **Browserless.io**: Proper connection management

## Troubleshooting

### Common Issues

**1. "Missing required API keys" Error**
- Ensure your `.env` file exists and contains all required keys
- Check that API keys are valid and have proper permissions

**2. Browser Connection Errors**
- Verify your Browserless.io API token is correct
- Check your internet connection
- Ensure you have sufficient Browserless.io credits

**3. Apollo.io API Errors**
- Verify your Apollo.io subscription includes API access
- Check your API rate limits haven't been exceeded
- Ensure the domain exists and is accessible

**4. PDF Generation Errors**
- Install required system dependencies for WeasyPrint
- On Ubuntu/Debian: `sudo apt-get install libpango-1.0-0 libharfbuzz0b libpangoft2-1.0-0`
- On macOS: `brew install pango`

### Debug Mode

Enable debug logging by modifying the logging level in `lead_generator.py`:

```python
logging.basicConfig(level=logging.DEBUG)
```

## Limitations & Considerations

- **LinkedIn Scraping**: Limited by LinkedIn's anti-bot measures
- **Google Searches**: Subject to rate limiting and CAPTCHA challenges
- **API Costs**: Apollo.io and Browserless.io usage may incur costs
- **Data Accuracy**: Scraped data quality depends on source availability

## Security Notes

- Never commit your `.env` file to version control
- Keep your API keys secure and rotate them regularly
- Use environment variables in production deployments
- Monitor your API usage to avoid unexpected charges

## Support & Maintenance

### Logs Location
- Application logs: `lead_generator.log`
- Error details are logged with timestamps

### Updates & Maintenance
- Regularly update dependencies: `pip install -r requirements.txt --upgrade`
- Monitor API changes from service providers
- Update selectors if websites change their structure

## License

This project is private and proprietary. All rights reserved.

## Contact

For technical support or questions about this lead generation system, please contact the development team.