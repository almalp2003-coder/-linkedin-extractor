import streamlit as st
import re
from datetime import datetime
from src.scraper  import search_linkedin_posts
from src.exporter import export_to_csv, export_to_excel

st.set_page_config(page_title="LinkedIn Post Extractor", page_icon="🔍", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #f9f7f4; color: #1a1a1a; }
    [data-testid="stSidebar"] { background-color: #f0ede8; border-right: 1px solid #e5e0d8; }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span { color: #3d3529 !important; }
    .post-card {
        background: #ffffff; border: 1px solid #e5e0d8;
        border-left: 4px solid #c96442;
        border-radius: 10px; padding: 16px 20px; margin-bottom: 12px;
    }
    .post-card.company { border-left-color: #7c6f5e; }
    .post-title   { font-size: 14px; font-weight: 600; color: #1a1a1a; margin-bottom: 6px; line-height: 1.4; }
    .post-snippet { font-size: 13px; color: #5a5040; line-height: 1.6; margin-bottom: 10px; }
    .post-meta    { font-size: 12px; color: #9c8c7a; display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
    .tag         { background: #fdf0eb; color: #c96442; padding: 2px 10px; border-radius: 12px; font-size: 11px; font-weight: 500; }
    .tag-company { background: #f0ede8; color: #7c6f5e; }
    .stat-box  { background: #ffffff; border: 1px solid #e5e0d8; border-radius: 10px; padding: 16px; text-align: center; }
    .stat-num  { font-size: 30px; font-weight: 700; color: #c96442; }
    .stat-text { font-size: 12px; color: #9c8c7a; margin-top: 4px; }
    .stButton > button {
        background-color: #c96442 !important; color: white !important;
        border: none !important; border-radius: 8px !important; font-weight: 600 !important;
    }
    .stButton > button:hover { background-color: #a8512f !important; }
    .stTextInput > div > div > input,
    .stSelectbox > div > div {
        background: #ffffff !important; border: 1px solid #e5e0d8 !important;
        border-radius: 8px !important; color: #1a1a1a !important;
    }
    .stTabs [data-baseweb="tab"] { color: #9c8c7a; }
    .stTabs [aria-selected="true"] { color: #c96442 !important; border-bottom-color: #c96442 !important; }
    h1, h2, h3 { color: #1a1a1a !important; }
    a { color: #c96442 !important; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## ⚙️ Settings")
    st.markdown("---")
    api_key = st.text_input("SerpAPI Key", type="password", placeholder="Paste key here, then press Enter")
    st.markdown("---")
    st.markdown("### Who to track")
    person_name  = st.text_input("Your LinkedIn profile name", value="Shayak Mazumder")
    company_name = st.text_input("Company", value="Adya AI")
    st.markdown("---")
    st.markdown("### How far back")
    time_range  = st.selectbox("Time range", ["Last 1 month", "Last 3 months", "Last 6 months", "Last 1 year"], index=2)
    max_results = st.slider("Max results per search", 5, 50, 20)
    st.markdown("---")
    st.markdown("""
    <div style='font-size:12px;color:#9c8c7a;line-height:1.8;'>
        <b style='color:#7c6f5e'>How it works:</b><br>
        1. Enter your SerpAPI key above<br>
        2. Click Run Search<br>
        3. Browse your LinkedIn mentions<br>
        4. Download as Excel or CSV<br><br>
        <a href='https://serpapi.com' style='color:#c96442;'>Get free API key →</a><br>
        <span style='font-size:11px;'>100 searches/month, no credit card</span>
    </div>
    """, unsafe_allow_html=True)

st.markdown("""
<div style='padding:20px 0 10px 0;'>
    <h1 style='font-size:26px;margin:0;color:#1a1a1a;'>LinkedIn Post Extractor</h1>
    <p style='color:#9c8c7a;font-size:14px;margin-top:6px;'>
        Find every public post mentioning
        <b style='color:#c96442'>Shayak Mazumder</b> and
        <b style='color:#7c6f5e'>Adya AI</b> on LinkedIn
    </p>
</div>
""", unsafe_allow_html=True)

col_btn, col_space = st.columns([2, 8])
with col_btn:
    run_clicked = st.button("Run Search", use_container_width=True)

st.markdown("---")

if "posts" not in st.session_state:
    st.session_state.posts = []
if "last_run" not in st.session_state:
    st.session_state.last_run = None

if run_clicked:
    if not api_key:
        st.error("Please paste your SerpAPI key in the left sidebar first.")
    else:
        with st.spinner("Searching LinkedIn via SerpAPI... (takes a few seconds)"):
            posts = search_linkedin_posts(
                api_key=api_key, person_name=person_name,
                company_name=company_name, time_range=time_range, how_many=max_results
            )
        if posts:
            st.session_state.posts    = posts
            st.session_state.last_run = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            st.success(f"Found {len(posts)} posts!")
        else:
            st.warning("No results found. Try a longer time range or different name spelling.")

def clean_snippet(text):
    text = re.sub(r'<[^>]+>', '', text)
    text = text.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return text.strip()

def show_posts(list_of_posts):
    for post in list_of_posts:
        is_company = post.get("source") == "Company"
        tag_class  = "tag-company" if is_company else "tag"
        tag_label  = "Adya AI" if is_company else person_name
        date_text  = post.get("date", "")
        snippet    = clean_snippet(post.get("snippet", ""))
        link       = post.get("link", "#")
        title      = post.get("title", "")
        card_class = "post-card company" if is_company else "post-card"
        date_html  = f"📅 {date_text}" if date_text else ""
        st.markdown(
            f"<div class='{card_class}'>"
            f"<div class='post-title'>{title}</div>"
            f"<div class='post-snippet'>{snippet}</div>"
            f"<div class='post-meta'>"
            f"<span class='{tag_class}'>{tag_label}</span>"
            f"{date_html}"
            f"&nbsp;&nbsp;<a href='{link}' target='_blank' style='color:#c96442;font-size:12px;'>View on LinkedIn →</a>"
            f"</div></div>",
            unsafe_allow_html=True
        )

if st.session_state.posts:
    posts         = st.session_state.posts
    total         = len(posts)
    person_count  = sum(1 for p in posts if p.get("source") == "Person")
    company_count = sum(1 for p in posts if p.get("source") == "Company")
    last_run_time = st.session_state.last_run or "—"

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"<div class='stat-box'><div class='stat-num'>{total}</div><div class='stat-text'>Total Posts Found</div></div>", unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div class='stat-box'><div class='stat-num'>{person_count}</div><div class='stat-text'>Mentions of You</div></div>", unsafe_allow_html=True)
    with c3:
        st.markdown(f"<div class='stat-box'><div class='stat-num'>{company_count}</div><div class='stat-text'>Adya AI Mentions</div></div>", unsafe_allow_html=True)
    with c4:
        st.markdown(f"<div class='stat-box'><div class='stat-num' style='font-size:13px;padding-top:8px;'>{last_run_time}</div><div class='stat-text'>Last Search</div></div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    all_tab, person_tab, company_tab = st.tabs([
        f"All Posts ({total})",
        f"{person_name} ({person_count})",
        f"Adya AI ({company_count})",
    ])
    with all_tab:
        show_posts(posts)
    with person_tab:
        p = [x for x in posts if x.get("source") == "Person"]
        show_posts(p) if p else st.info("No personal mentions found.")
    with company_tab:
        c = [x for x in posts if x.get("source") == "Company"]
        show_posts(c) if c else st.info("No Adya AI posts found.")

    st.markdown("---")
    st.markdown("### Download Your Results")
    dl1, dl2, _ = st.columns([2, 2, 6])
    with dl1:
        st.download_button("Download CSV", data=export_to_csv(posts),
            file_name=f"linkedin_posts_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv", use_container_width=True)
    with dl2:
        st.download_button("Download Excel", data=export_to_excel(posts),
            file_name=f"linkedin_posts_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True)

else:
    st.markdown("""
    <div style='text-align:center;padding:70px 20px;'>
        <div style='font-size:52px;margin-bottom:16px;'>🔍</div>
        <h3 style='color:#3d3529;margin-bottom:10px;'>Ready to search</h3>
        <p style='font-size:14px;color:#9c8c7a;line-height:1.8;'>
            Paste your SerpAPI key in the left sidebar<br>
            then click <b style='color:#c96442'>Run Search</b>
        </p>
        <p style='font-size:13px;margin-top:20px;'>
            No key yet? <a href='https://serpapi.com' target='_blank' style='color:#c96442;'>Get one free at serpapi.com →</a><br>
            <span style='font-size:12px;color:#9c8c7a;'>100 searches/month, no credit card needed</span>
        </p>
    </div>
    """, unsafe_allow_html=True)
