"""
Input: Prompt the user to enter a domain name (e.g., DigitalNomadHQ.com) in the command line. (DONE)

Keyword Generation: Take the input domain and make an API call to Gemini to generate a strategic list of search keywords for finding both corporate and social media leads. (DONE)


Lead Sourcing (Scraping): Use the generated keywords to perform searches on Google and LinkedIn. This must be done via a browserless.io controlled via playwright library, to handle proxies and avoid blocks.


Lead Enrichment: For each corporate lead found, make an API call to Apollo.io using the lead's company domain to find and enrich the data with specific C-level contact information (name, title, email, LinkedIn URL).



Data Compilation: Aggregate and structure all the found leads (up to 15, segmented into "Corporate" and "Social Media" categories).



PDF Report Generation: Dynamically generate a professional, well-designed PDF report from the compiled data. The styling and layout should be clean and premium. We will use a library like WeasyPrint for this.



Output: Save the final PDF report to a local folder on the computer, named something like Report-DomainName.pdf.

"""