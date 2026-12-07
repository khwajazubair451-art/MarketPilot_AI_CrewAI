"""MarketPilot AI: multi-agent market intelligence research using CrewAI."""
from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv
from crewai import Agent, Crew, LLM, Process, Task
from crewai_tools import ScrapeWebsiteTool
from ddgs import DDGS
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

load_dotenv(override=True)

class SearchInput(BaseModel):
    query: str = Field(..., description="A focused web search query.")
    max_results: int = Field(default=5, ge=1, le=8)

class DuckDuckGoSearchTool(BaseTool):
    name: str = "web_search"
    description: str = "Search the live web and return result titles, URLs, and snippets."
    args_schema: type[BaseModel] = SearchInput

    def _run(self, query: str, max_results: int = 5) -> str:
        try:
            results = DDGS().text(query, max_results=max_results)
        except Exception as exc:
            return f"Web search failed: {exc}"
        if not results:
            return f"No results found for: {query}"
        return "\n\n".join(
            f"{i}. {item.get('title', 'Untitled')}\nURL: {item.get('href', '')}\n"
            f"Snippet: {item.get('body', '')}"
            for i, item in enumerate(results, 1)
        )

def build_llm() -> LLM:
    """Configure CrewAI to use the user's Groq API key."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Add your Groq key to the .env file.")
    model = os.getenv("CREWAI_MODEL", "groq/llama-3.3-70b-versatile").strip()
    return LLM(
        model=model,
        api_key=api_key,
        temperature=0.2,
        max_tokens=120
    )

def build_market_crew(topic: str, industry: str = "General", region: str = "Global",
                      verbose: bool = False) -> Crew:
    llm = build_llm()
    tools = [DuckDuckGoSearchTool(), ScrapeWebsiteTool()]

    market_analyst = Agent(
        role="Market Research Analyst",
        goal="Understand the target market, its size indicators, customer segments, demand drivers, and trends.",
        backstory="You are a careful market analyst who distinguishes verified facts from estimates and always records sources.",
        llm=llm, verbose=verbose, allow_delegation=False, max_iter=1, system_template='\nYou do not have access to external tools.\nNever attempt to call web.run, browser, search, or any other tool.\nUse only the research evidence supplied in the task and your general knowledge.\nClearly label unsupported figures and assumptions.\nKeep your answer concise.\n'
    )
    competitor_analyst = Agent(
        role="Competitive Intelligence Analyst",
        goal="Identify relevant competitors, compare their offerings, positioning, strengths, weaknesses, and public pricing where available.",
        backstory="You specialize in competitive intelligence using public information and never invent competitor facts.",
        llm=llm, verbose=verbose, allow_delegation=False, max_iter=1, system_template='\nYou do not have access to external tools.\nNever attempt to call web.run, browser, search, or any other tool.\nUse only the research evidence supplied in the task and your general knowledge.\nClearly label unsupported figures and assumptions.\nKeep your answer concise.\n'
    )
    opportunity_analyst = Agent(
        role="Business Opportunity Analyst",
        goal="Identify customer pain points, market gaps, opportunities, risks, and practical recommendations.",
        backstory="You translate market evidence into actionable business opportunities and clearly label assumptions.",
        llm=llm, verbose=verbose, allow_delegation=False, max_iter=1, system_template='\nYou do not have access to external tools.\nNever attempt to call web.run, browser, search, or any other tool.\nUse only the research evidence supplied in the task and your general knowledge.\nClearly label unsupported figures and assumptions.\nKeep your answer concise.\n'
    )
    fact_checker = Agent(
        role="Research Verification Analyst",
        goal="Check important claims, dates, figures, and URLs for consistency and flag unsupported statements.",
        backstory="You are skeptical, evidence-focused, and transparent about uncertainty and missing data.",
        llm=llm, verbose=verbose, allow_delegation=False, max_iter=1, system_template='\nYou do not have access to external tools.\nNever attempt to call web.run, browser, search, or any other tool.\nUse only the research evidence supplied in the task and your general knowledge.\nClearly label unsupported figures and assumptions.\nKeep your answer concise.\n'
    )
    report_writer = Agent(
        role="Executive Intelligence Report Writer",
        goal="Turn the team's findings into a concise, decision-ready executive intelligence report.",
        backstory="You write clear reports for founders, executives, and investment teams. You never present estimates as verified facts.",
        llm=LLM(
            model=os.getenv("CREWAI_MODEL"),
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0.2,
            max_tokens=350
        ), verbose=verbose, allow_delegation=False, max_iter=1, system_template='\nYou do not have access to external tools.\nNever attempt to call web.run, browser, search, or any other tool.\nUse only the research evidence supplied in the task and your general knowledge.\nClearly label unsupported figures and assumptions.\nKeep your answer concise.\n'
    )

    market_task = Task(
        description=(
            "Research the market for: {topic}. Industry: {industry}. Region: {region}. "
            "Use live web search and scrape relevant sources. Cover customer segments, "
            "demand drivers, market direction, trends, and any credible quantitative indicators. "
            "Cite URLs next to claims. Clearly label unavailable data."
        ),
        expected_output="A sourced market overview with trends, customer segments, evidence, and source URLs.",
        agent=market_analyst
    )
    competitor_task = Task(
        description=(
            "For {topic} in {industry} and {region}, identify up to 5 relevant competitors or alternatives. "
            "Compare products/services, target customers, positioning, differentiators, and publicly available "
            "pricing. Search and scrape public sources. Do not fabricate missing information."
        ),
        expected_output="A competitor comparison with source URLs and explicit unknowns.",
        agent=competitor_analyst
    )
    opportunity_task = Task(
        description=(
            "Using the market and competitor research in the preceding tasks, identify customer pain points, "
            "underserved segments, market gaps, potential business opportunities, risks, and 3 practical "
            "recommendations for a company considering {topic} in {region}. Distinguish evidence from inference."
        ),
        expected_output="An opportunity and risk assessment with evidence, assumptions, and recommendations.",
        agent=opportunity_analyst,
        context=[market_task, competitor_task]
    )
    verification_task = Task(
        description=(
            "Review the preceding research. Check whether important factual claims are supported by the cited "
            "public sources. Flag weak evidence, conflicting figures, stale dates, and unsupported claims. "
            "Do not claim a source was checked unless you actually inspect it."
        ),
        expected_output="A verification note listing supported claims, caveats, and claims requiring further validation.",
        agent=fact_checker,
        context=[market_task, competitor_task, opportunity_task]
    )
    final_task = Task(
        description=(
            "Prepare an executive market intelligence report for {topic} ({industry}; {region}) using all prior "
            "agent findings. Use exactly these sections: Executive Summary; Market Landscape; Customer Needs "
            "and Trends; Competitor Snapshot; Opportunities; Risks and Unknowns; Recommended Next Steps; "
            "Sources. Include a concise competitor table where possible. Include only URLs supplied or inspected "
            "during research. Label estimates, assumptions, and limitations. This is desk research, not investment advice."
        ),
        expected_output="A polished Markdown executive report with the specified sections and source URLs.",
        agent=report_writer,
        context=[market_task, competitor_task, opportunity_task, verification_task]
    )

    return Crew(
        agents=[market_analyst, competitor_analyst, opportunity_analyst, fact_checker, report_writer],
        tasks=[market_task, competitor_task, opportunity_task, verification_task, final_task],
        process=Process.sequential,
        verbose=verbose
    )


async def run_market_research(
    topic: str,
    industry: str = "General",
    region: str = "Global",
    verbose: bool = False
) -> str:

    if not topic.strip():
        raise ValueError("Please enter a research topic.")

    print("Collecting initial web research...")

    search_tool = DuckDuckGoSearchTool()
    search_context = search_tool._run(
        query=f"{topic} {industry} {region} market trends competitors",
        max_results=2
    )

    research_topic = (
        f"{topic}\n\nInitial web research evidence:\n"
        f"{search_context[:1200]}\n\n"
        "Use this evidence as a starting point. "
        "Clearly distinguish verified facts from assumptions."
    )

    crew = build_market_crew(
        research_topic, industry, region, verbose
    )

    result = await crew.kickoff_async(
        inputs={
            "topic": research_topic,
            "industry": industry,
            "region": region
        }
    )

    report = (result.raw or str(result)).strip()

    if not report:
        raise RuntimeError("The research crew returned an empty report.")

    Path("reports").mkdir(exist_ok=True)
    Path("reports/marketpilot_final_report.md").write_text(
        report + "\n", encoding="utf-8"
    )

    return report
