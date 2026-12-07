# MarketPilot AI — CrewAI Multi-Agent Market Intelligence

MarketPilot AI is a prototype market intelligence platform. A team of five CrewAI agents researches a market, analyzes competitors, identifies opportunities and risks, checks evidence, and prepares an executive Markdown report.

## Agents
1. Market Research Analyst — market landscape, customer segments, trends and evidence.
2. Competitive Intelligence Analyst — competitor positioning and public information.
3. Business Opportunity Analyst — gaps, opportunities, risks and recommendations.
4. Research Verification Analyst — checks claims, dates, sources and uncertainty.
5. Executive Intelligence Report Writer — produces the final decision-ready report.

## Tools
- DuckDuckGo live web search (no search API key required)
- CrewAI ScrapeWebsiteTool for reading public web pages
- Groq LLM configured through `GROQ_API_KEY`
- Streamlit interface

## Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```
Add your own Groq API key to `.env`, save, then run:
```powershell
streamlit run app.py
```

CLI alternative:
```powershell
python -c "from main import run_market_research; print(run_market_research('AI customer support software for Pakistani SMEs','Software / SaaS','Pakistan'))"
```

## Security
Never commit `.env`, API keys, customer data, or private business information. The included `.env.example` contains placeholders only.

## Important limitations
This is a functional prototype for public-source desk research. Search coverage and website scraping can vary. The generated report may contain errors or incomplete information; verify important claims and figures before business or investment decisions. It is not a substitute for professional due diligence.

## Suggested demo
Research: `AI-powered customer support platforms for small e-commerce businesses in Pakistan`
Industry: `Software / SaaS`
Region: `Pakistan`

## Roadmap
- Add source-quality scoring and citation validation.
- Add persistent report history and downloadable PDF.
- Add user authentication and role-based access.
- Add approved company data connectors.
- Add monitoring, cost controls, caching, and evaluation datasets.
