import streamlit as st
from main import run_market_research

st.set_page_config(page_title="MarketPilot AI", page_icon="📊", layout="wide")

st.markdown("""
<style>
.stApp { background: #081321; color: #eef5ff; }
[data-testid="stSidebar"] { background: #0d1b2c; }
.block-container { padding-top: 2rem; max-width: 1250px; }
.hero { padding: 26px 28px; border: 1px solid #1c4260; border-radius: 18px;
        background: linear-gradient(120deg,#102b43,#0d1b2c); margin-bottom: 22px; }
.hero h1 { color: #49c5e8; margin-bottom: 4px; }
.hero p { color: #c4d5e6; font-size: 1.05rem; }
.metric { padding: 16px; border-radius: 14px; background: #10243a; border: 1px solid #1b3d59; }
div.stButton > button { background: #16a6c7; color: white; border: 0; border-radius: 9px; font-weight: 650; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>📊 MarketPilot AI</h1>
  <p>Your multi-agent market intelligence team — market research, competitor analysis,
  opportunity discovery, fact-checking, and executive reporting.</p>
</div>
""", unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
for col, title, desc in [
    (c1, "5 AI specialists", "Collaborative research workflow"),
    (c2, "Live web research", "Search and scrape public sources"),
    (c3, "Decision-ready output", "Executive report with caveats"),
]:
    with col:
        st.markdown(f'<div class="metric"><h3>{title}</h3><span>{desc}</span></div>', unsafe_allow_html=True)

st.write("")
with st.sidebar:
    st.subheader("Research settings")
    industry = st.selectbox("Industry", ["General", "E-commerce", "Healthcare", "FinTech", "Education", "Software / SaaS", "Retail", "Energy", "Other"])
    region = st.text_input("Geographic market", "Pakistan")
    show_logs = st.checkbox("Show CrewAI execution logs", value=False)
    st.caption("Research uses publicly available web sources. Verify critical findings independently.")

st.subheader("Start a market intelligence report")
topic = st.text_area("What market, product, or business idea should the agents investigate?",
                     placeholder="Example: AI-powered customer support software for small e-commerce businesses in Pakistan",
                     height=100)
run = st.button("🚀 Run AI Research Team", use_container_width=True)

if run:
    if not topic.strip():
        st.warning("Please enter a research topic.")
    else:
        try:
            with st.spinner("Your five AI specialists are researching, comparing, checking, and preparing the report. This may take several minutes..."):
                report = run_market_research(topic, industry, region, verbose=show_logs)
            st.success("Research report generated.")
            st.markdown(report)
            st.download_button("⬇️ Download research report", data=report,
                               file_name="MarketPilot_Executive_Report.md",
                               mime="text/markdown", use_container_width=True)
        except Exception as exc:
            st.error(f"Research could not be completed: {exc}")
            st.info("Check that GROQ_API_KEY is set in your .env file and that your internet connection is available.")

st.divider()
st.caption("MarketPilot AI | CrewAI multi-agent research prototype | Public-source desk research, not investment advice.")
