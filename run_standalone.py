
from pathlib import Path
from main import build_market_crew

topic = "AI-powered customer support platforms for small and medium-sized e-commerce businesses in Pakistan"
industry = "Software / SaaS"
region = "Pakistan"

print("Starting MarketPilot AI...")
crew = build_market_crew(topic, industry, region, verbose=True)

result = crew.kickoff(inputs={
    "topic": topic,
    "industry": industry,
    "region": region
})

report = (result.raw or str(result)).strip()

Path("reports").mkdir(exist_ok=True)
Path("reports/marketpilot_final_report.md").write_text(
    report + "\n", encoding="utf-8"
)

print("\nMARKETPILOT RESEARCH COMPLETED!")
print(report)
print("\nReport saved in reports/marketpilot_final_report.md")
