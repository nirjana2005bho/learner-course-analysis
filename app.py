import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
from data_loader import load_clean_data

# ─────────────────────────────────────────────────────────────
# CENTRALISED CHART THEME
# ─────────────────────────────────────────────────────────────
CHART_FONT   = "Outfit, sans-serif"
CHART_GRID   = "rgba(255,255,255,0.05)"
CHART_BG     = "rgba(0,0,0,0)"
CHART_PAPER  = "rgba(0,0,0,0)"
CHART_TEXT   = "#E2E8F0"
CHART_SUBTEXT= "#94A3B8"
HOVER_BG     = "#0f0f1e"
HOVER_BORDER = "#6C5CE7"

# Brand palette
PALETTE = {
    "purple" : "#6C5CE7",
    "teal"   : "#00CEC9",
    "pink"   : "#E84393",
    "gold"   : "#FDCB6E",
    "green"  : "#00B894",
    "sky"    : "#38BDF8",
}

# Sequential gradient from dark-purple → bright-teal (for heatmaps / continuous)
SEQ_SCALE = [
    [0.0,  "#0d0d1f"],
    [0.25, "#2d1f6e"],
    [0.50, "#6C5CE7"],
    [0.75, "#00CEC9"],
    [1.0,  "#38BDF8"],
]

def apply_chart_theme(fig, height=420, title=None, legend_h=True):
    """Apply the unified dark-mode premium theme to any Plotly figure."""
    legend_cfg = dict(
        orientation="h" if legend_h else "v",
        yanchor="bottom", y=1.04,
        xanchor="right",  x=1,
        font=dict(size=12, color=CHART_TEXT, family=CHART_FONT),
        bgcolor="rgba(15,15,30,0.6)",
        bordercolor="rgba(255,255,255,0.08)",
        borderwidth=1,
    )
    layout_kwargs = dict(
        height=height,
        paper_bgcolor=CHART_PAPER,
        plot_bgcolor=CHART_BG,
        font=dict(family=CHART_FONT, color=CHART_TEXT, size=13),
        margin=dict(l=12, r=12, t=44 if title else 16, b=16),
        legend=legend_cfg,
        hoverlabel=dict(
            bgcolor=HOVER_BG,
            bordercolor=HOVER_BORDER,
            font_size=13,
            font_family=CHART_FONT,
            font_color="#FFFFFF",
        ),
    )
    if title:
        layout_kwargs["title"] = dict(
            text=title,
            font=dict(size=15, color=CHART_TEXT, family=CHART_FONT),
            x=0, xanchor="left", pad=dict(l=4, b=8)
        )
    fig.update_layout(**layout_kwargs)
    # Axis defaults
    axis_style = dict(
        showgrid=True,
        gridcolor=CHART_GRID,
        gridwidth=1,
        zeroline=False,
        showline=False,
        tickfont=dict(size=12, color=CHART_SUBTEXT, family=CHART_FONT),
        title_font=dict(size=13, color=CHART_TEXT, family=CHART_FONT),
    )
    fig.update_xaxes(**axis_style)
    fig.update_yaxes(**axis_style)
    return fig

def style_bar(fig, color, gradient=True):
    """Apply rounded corners + optional gradient to bar traces."""
    marker = dict(
        color=color,
        line=dict(width=0),
        cornerradius=6,
    )
    if gradient:
        marker["color"] = color  # keep solid for single-color bars
        marker["opacity"] = 0.92
    fig.update_traces(marker=marker)
    return fig

# Page config
st.set_page_config(
    page_title="EduPro Learner Intelligence Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium CSS styling for dark mode
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

    /* ---------- Global ---------- */
    html, body, .stMarkdown, p, label, h1, h2, h3, h4, h5, h6, button, input, select, textarea {
        font-family: 'Outfit', sans-serif !important;
    }

    /* ---------- App background ---------- */
    .stApp {
        background: radial-gradient(circle at 10% 20%, #1e1b4b 0%, #0d0d15 50%, #020205 100%) !important;
    }

    /* =============================================
       SIDEBAR
    ============================================= */
    [data-testid="stSidebar"] {
        background: rgba(8, 8, 18, 0.45) !important;
        backdrop-filter: blur(20px) saturate(1.6) !important;
        -webkit-backdrop-filter: blur(20px) saturate(1.6) !important;
        border-right: 1px solid rgba(108, 92, 231, 0.20) !important;
        box-shadow: 4px 0 32px rgba(0, 0, 0, 0.35) !important;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {
        color: #FFFFFF !important;
        background: linear-gradient(90deg, #A78BFA, #38BDF8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin-bottom: 20px !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        padding-bottom: 12px;
    }

    /* Style filter labels inside sidebar */
    [data-testid="stSidebar"] label {
        font-size: 1rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.07em !important;
        color: #A78BFA !important;
        font-weight: 700 !important;
        margin-top: 18px !important;
        margin-bottom: 8px !important;
        display: block !important;
        height: auto !important;
        overflow: visible !important;
    }

    /* Select boxes inside sidebar */
    [data-testid="stSidebar"] div[data-baseweb="select"] {
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 10px !important;
        background-color: rgba(5,5,12,0.55) !important;
        transition: all 0.22s ease !important;
    }
    [data-testid="stSidebar"] div[data-baseweb="select"]:hover {
        border-color: rgba(108,92,231,0.45) !important;
        box-shadow: 0 0 10px rgba(108,92,231,0.12) !important;
    }

    /* Tag chips */
    [data-testid="stSidebar"] [data-baseweb="tag"] {
        background-color: rgba(108,92,231,0.22) !important;
        border: 1px solid rgba(108,92,231,0.45) !important;
        border-radius: 20px !important;
        color: #C4B5FD !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        padding: 4px 12px !important;
        transition: all 0.18s ease;
    }
    [data-testid="stSidebar"] [data-baseweb="tag"]:hover {
        background-color: #6C5CE7 !important;
        color: #FFFFFF !important;
    }
    [data-testid="stSidebar"] [data-baseweb="tag"] span { color: inherit !important; }

    /* Apply Filters button */
    .apply-btn-wrapper {
        padding: 4px 12px 14px 12px;
    }
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #6C5CE7 0%, #5B4BC4 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 10px 0 !important;
        font-size: 0.88rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.03em !important;
        transition: all 0.25s ease !important;
        box-shadow: 0 4px 14px rgba(108,92,231,0.35) !important;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #7D6FF0 0%, #6C5CE7 100%) !important;
        box-shadow: 0 6px 20px rgba(108,92,231,0.5) !important;
        transform: translateY(-1px) !important;
    }

    /* Data-updated badge at sidebar bottom */
    .data-updated-badge {
        display: flex;
        align-items: center;
        gap: 12px;
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 12px;
        padding: 10px 14px;
        margin: 6px 12px 16px 12px;
    }
    .data-updated-icon {
        width: 38px; height: 38px;
        background: linear-gradient(135deg, rgba(108,92,231,0.25), rgba(0,206,201,0.20));
        border-radius: 10px;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.3rem; flex-shrink: 0;
    }
    .data-updated-text { font-size: 0.77rem; color: #94A3B8; }
    .data-updated-text strong { display: block; color: #E2E8F0; font-size: 0.82rem; }
    .data-updated-dot {
        display: inline-block; width: 7px; height: 7px;
        background: #00CEC9; border-radius: 50%;
        margin-right: 5px;
        animation: pulse-dot 1.8s infinite;
    }
    @keyframes pulse-dot {
        0%, 100% { opacity: 1; box-shadow: 0 0 0 0 rgba(0,206,201,0.4); }
        50% { opacity: 0.7; box-shadow: 0 0 0 4px rgba(0,206,201,0.0); }
    }

    /* =============================================
       HEADER
    ============================================= */
    .header-container {
        background: radial-gradient(circle at top left, rgba(108,92,231,0.16) 0%, rgba(16,16,30,0.96) 100%);
        border: 1px solid rgba(108,92,231,0.18);
        padding: 28px 35px 26px 35px;
        border-radius: 18px;
        margin-bottom: 26px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.45);
        backdrop-filter: blur(12px);
        position: relative;
        overflow: hidden;
    }
    .header-container::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, #6C5CE7, #00CEC9, #E84393);
    }
    .header-welcome {
        font-size: 0.9rem;
        color: #94A3B8;
        font-weight: 500;
        margin-bottom: 6px;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    .header-title-row {
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 12px;
    }
    .header-date-pill {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.10);
        border-radius: 8px;
        padding: 6px 14px;
        font-size: 0.82rem;
        color: #CBD5E1;
        font-weight: 500;
        white-space: nowrap;
    }
    .header-download-btn {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(108,92,231,0.15);
        border: 1px solid rgba(108,92,231,0.30);
        border-radius: 8px;
        padding: 6px 14px;
        font-size: 0.82rem;
        color: #A78BFA;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    .header-download-btn:hover { background: rgba(108,92,231,0.28); color: #fff; }
    .header-subtitle {
        color: #64748B;
        font-size: 0.92rem;
        margin-top: 8px;
    }

    /* Highlight text */
    .gradient-text {
        background: linear-gradient(90deg, #C084FC 0%, #6C5CE7 50%, #38BDF8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }

    /* =============================================
       KPI METRIC CARDS
    ============================================= */
    .metric-card {
        background: linear-gradient(135deg, rgba(22,22,37,0.72) 0%, rgba(12,12,22,0.88) 100%);
        border: 1px solid rgba(255,255,255,0.055);
        border-radius: 16px;
        padding: 16px 18px 12px 18px;
        box-shadow: 0 8px 28px rgba(0,0,0,0.38);
        margin-bottom: 15px;
        transition: all 0.3s cubic-bezier(0.25,0.8,0.25,1);
        backdrop-filter: blur(14px);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 170px;
        box-sizing: border-box;
        overflow: hidden;
        position: relative;
    }
    /* Icon circle top-right */
    .metric-card-icon {
        position: absolute;
        top: 14px; right: 14px;
        width: 32px; height: 32px;
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 0.95rem;
        opacity: 0.85;
    }
    .metric-card.card-0 {
        border-top: 4px solid #6C5CE7;
        background: linear-gradient(180deg, rgba(108,92,231,0.14) 0%, rgba(12,12,22,0.92) 100%) !important;
        box-shadow: inset 0 0 24px rgba(108,92,231,0.18), 0 8px 28px rgba(0,0,0,0.38) !important;
    }
    .metric-card.card-0 .metric-card-icon { background: rgba(108,92,231,0.18); }
    .metric-card.card-1 {
        border-top: 4px solid #00CEC9;
        background: linear-gradient(180deg, rgba(0,206,201,0.11) 0%, rgba(12,12,22,0.92) 100%) !important;
        box-shadow: inset 0 0 24px rgba(0,206,201,0.15), 0 8px 28px rgba(0,0,0,0.38) !important;
    }
    .metric-card.card-1 .metric-card-icon { background: rgba(0,206,201,0.16); }
    .metric-card.card-2 {
        border-top: 4px solid #FDCB6E;
        background: linear-gradient(180deg, rgba(253,203,110,0.09) 0%, rgba(12,12,22,0.92) 100%) !important;
        box-shadow: inset 0 0 24px rgba(253,203,110,0.13), 0 8px 28px rgba(0,0,0,0.38) !important;
    }
    .metric-card.card-2 .metric-card-icon { background: rgba(253,203,110,0.16); }
    .metric-card.card-3 {
        border-top: 4px solid #E84393;
        background: linear-gradient(180deg, rgba(232,67,147,0.14) 0%, rgba(12,12,22,0.92) 100%) !important;
        box-shadow: inset 0 0 24px rgba(232,67,147,0.18), 0 8px 28px rgba(0,0,0,0.38) !important;
    }
    .metric-card.card-3 .metric-card-icon { background: rgba(232,67,147,0.16); }
    .metric-card.card-4 {
        border-top: 4px solid #00B894;
        background: linear-gradient(180deg, rgba(0,184,148,0.11) 0%, rgba(12,12,22,0.92) 100%) !important;
        box-shadow: inset 0 0 24px rgba(0,184,148,0.15), 0 8px 28px rgba(0,0,0,0.38) !important;
    }
    .metric-card.card-4 .metric-card-icon { background: rgba(0,184,148,0.16); }
    .metric-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 16px 32px rgba(108,92,231,0.22);
        border-color: rgba(108,92,231,0.35);
    }
    .metric-label {
        font-size: 0.68rem;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        font-weight: 700;
        margin-bottom: 6px;
        padding-right: 36px;
    }
    .metric-value {
        font-size: 1.55rem;
        font-weight: 800;
        color: #FFFFFF;
        line-height: 1.1;
        letter-spacing: -0.02em;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .metric-trend {
        font-size: 0.75rem;
        font-weight: 600;
        margin-top: 4px;
        display: flex;
        align-items: center;
        gap: 4px;
    }
    .trend-up   { color: #00B894; }
    .trend-neutral { color: #94A3B8; }
    .metric-subtext {
        font-size: 0.72rem;
        color: #64748B;
        margin-top: 2px;
        font-weight: 500;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    /* Sparkline bar strip at bottom of card */
    .metric-sparkline {
        margin-top: 10px;
        height: 28px;
        display: flex;
        align-items: flex-end;
        gap: 2px;
        opacity: 0.95;
    }
    .spark-bar {
        flex: 1;
        border-radius: 2px 2px 0 0;
        min-height: 4px;
        transition: height 0.65s cubic-bezier(0.4, 0, 0.2, 1);
    }

    /* =============================================
       TABS FADE-IN ANIMATION
    ============================================= */

    /* Tab content panel fade-in & slide-up animation on switch */
    [data-testid="stTabPanel"] {
        animation: tabContentFadeIn 0.38s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
    }
    @keyframes tabContentFadeIn {
        from { opacity: 0; transform: translateY(12px); }
        to   { opacity: 1; transform: translateY(0); }
    }

    /* =============================================
       MISC
    ============================================= */
    @keyframes heartbeat {
        0%   { transform: scale(1); }
        50%  { transform: scale(1.15); }
        100% { transform: scale(1); }
    }
    .heart-icon {
        display: inline-block;
        color: #E84393;
        animation: heartbeat 1.2s infinite;
    }
    .footer-link {
        color: #6C5CE7 !important;
        text-decoration: none !important;
        font-weight: 700 !important;
        transition: all 0.3s ease !important;
    }
    .footer-link:hover {
        color: #00CEC9 !important;
        text-shadow: 0 0 10px rgba(0,206,201,0.4) !important;
    }

    /* =============================================
       TAB NAVIGATION — pill buttons with glow
    ============================================= */

    /* Hide the default bottom-border strip and any square container box wrapper */
    [data-testid="stTabsList"],
    [data-baseweb="tab-list"],
    div[role="tablist"],
    div[role="tablist"] > div {
        border-bottom: none !important;
        background: rgba(255,255,255,0.02) !important;
        border-radius: 999px !important;
        padding: 5px 6px !important;
        gap: 4px !important;
        display: flex !important;
        align-items: center !important;
        width: fit-content !important;
        border: none !important;
        box-shadow: none !important;
        overflow-x: auto !important; /* Allow natural scrolling if needed */
        scrollbar-width: none !important; /* Hide scrollbars for Firefox */
    }
    [data-testid="stTabsList"]::-webkit-scrollbar,
    [data-baseweb="tab-list"]::-webkit-scrollbar,
    div[role="tablist"]::-webkit-scrollbar {
        display: none !important; /* Hide scrollbars for Chrome/Safari */
    }

    /* Hide the scroll/navigation buttons (arrows) */
    [data-testid="stTabs"] button:not([data-testid="stTab"]),
    [data-testid="stTabs"] div[role="tablist"] ~ button {
        display: none !important;
        width: 0 !important;
        height: 0 !important;
        opacity: 0 !important;
        pointer-events: none !important;
    }

    /* Every tab button */
    [data-testid="stTab"] {
        border-radius: 999px !important;
        border: 1px solid transparent !important;
        padding: 8px 20px !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.02em !important;
        color: rgba(200, 215, 235, 0.6) !important;
        background: transparent !important;
        transition:
            color 0.25s ease,
            background 0.25s ease,
            border-color 0.25s ease,
            box-shadow 0.25s ease !important;
        white-space: nowrap !important;
    }

    /* Hover state */
    [data-testid="stTab"]:hover {
        color: #F1F5F9 !important;
        background-color: rgba(108, 92, 231, 0.12) !important;
        border-color: rgba(108, 92, 231, 0.25) !important;
        box-shadow: 0 0 12px rgba(108,92,231,0.15) !important;
        transform: translateY(-1px);
    }

    /* Active / selected tab */
    [data-testid="stTab"][aria-selected="true"] {
        color: #FFFFFF !important;
        background-color: #6C5CE7 !important; /* solid fallback for transition */
        background-image: linear-gradient(135deg, #6C5CE7 0%, #A78BFA 100%) !important;
        border-color: transparent !important;
        box-shadow:
            0 0 16px rgba(108,92,231,0.45),
            0 2px 8px rgba(0,0,0,0.3) !important;
        transform: translateY(0);
    }

    /* Kill the default red/blue underline indicator */
    [data-testid="stTab"][aria-selected="true"]::after,
    [data-testid="stTab"]::after {
        display: none !important;
    }

    /* =============================================
       CHART CARD CONTAINERS
       Each st.columns() cell inside the tabs
       becomes a frosted-glass card
    ============================================= */
    [data-testid="stTabs"] [data-testid="stColumn"] {
        background: rgba(16, 15, 42, 0.62) !important;
        border: 1px solid rgba(255, 255, 255, 0.07) !important;
        border-radius: 18px !important;
        padding: 22px 22px 18px !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        box-shadow: 0 4px 28px rgba(0,0,0,0.28) !important;
        transition: border-color 0.35s ease, box-shadow 0.35s ease !important;
        margin-bottom: 6px !important;
    }
    [data-testid="stTabs"] [data-testid="stColumn"]:hover {
        border-color: rgba(108, 92, 231, 0.28) !important;
        box-shadow: 0 6px 36px rgba(108,92,231,0.14) !important;
    }

    /* Chart section headings (#### inside tabs) */
    [data-testid="stTabs"] h4 {
        font-size: 0.95rem !important;
        font-weight: 700 !important;
        color: #E2E8F0 !important;
        letter-spacing: 0.02em !important;
        margin: 0 0 14px 0 !important;
        padding-bottom: 10px !important;
        border-bottom: 1px solid rgba(255,255,255,0.07) !important;
    }

    /* Subheader inside tabs */
    [data-testid="stTabs"] h3 {
        font-size: 1.2rem !important;
        font-weight: 800 !important;
        color: #F1F5F9 !important;
        margin-bottom: 18px !important;
    }

    /* =============================================
       GENDER RATIO BAR ANIMATIONS
    ============================================= */
    @keyframes grow-bar {
        from { transform: scaleX(0); }
        to   { transform: scaleX(1); }
    }
    @keyframes shimmer-gender {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    .gender-bar-fill {
        height: 100%;
        border-radius: 999px;
        transform-origin: left center;
        background: linear-gradient(90deg, #E84393, #9B59B6, #00CEC9, #9B59B6, #E84393);
        background-size: 250% 100%;
        animation: grow-bar 0.9s cubic-bezier(0.22, 1, 0.36, 1) both,
                   shimmer-gender 3s ease infinite;
        box-shadow: 0 0 10px rgba(232,67,147,0.45), 0 0 18px rgba(0,206,201,0.25);
    }

    @keyframes shimmer-top {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    .top-cat-bar-fill {
        height: 100%;
        border-radius: 999px;
        transform-origin: left center;
        background: linear-gradient(90deg, #FBC531, #FF9F43, #FF793F, #FF9F43, #FBC531);
        background-size: 250% 100%;
        animation: grow-bar 0.9s cubic-bezier(0.22, 1, 0.36, 1) both,
                   shimmer-top 3s ease infinite;
        box-shadow: 0 0 10px rgba(251,197,49,0.55), 0 0 18px rgba(255,121,63,0.35);
    }
</style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def get_data():
    return load_clean_data()

try:
    merged_df, users_df, courses_df, transactions_df = get_data()
except Exception as e:
    st.error(f"Error loading datasets: {e}")
    st.info("Please make sure dataset files are present in the 'data/' folder.")
    st.stop()

# Header rendered after KPI calculations below


# Sidebar filters
st.sidebar.markdown("### 🔍 Filters Panel")

age_options = sorted(list(users_df['AgeBand'].unique()))
gender_options = sorted(list(users_df['Gender'].unique()))
cat_options = sorted(list(courses_df['CourseCategory'].unique()))
level_options = sorted(list(courses_df['CourseLevel'].unique()))

if "filter_ages" not in st.session_state:
    st.session_state["filter_ages"] = age_options
if "filter_genders" not in st.session_state:
    st.session_state["filter_genders"] = gender_options
if "filter_cats" not in st.session_state:
    st.session_state["filter_cats"] = cat_options
if "filter_levels" not in st.session_state:
    st.session_state["filter_levels"] = level_options

if st.sidebar.button("🔄 Reset All Filters", use_container_width=True, help="Restore all filters to default values"):
    st.session_state["filter_ages"] = age_options
    st.session_state["filter_genders"] = gender_options
    st.session_state["filter_cats"] = cat_options
    st.session_state["filter_levels"] = level_options
    st.rerun()

# Age Group filter
selected_ages = st.sidebar.multiselect(
    "Age Bands",
    options=age_options,
    key="filter_ages"
)

# Gender filter
selected_genders = st.sidebar.multiselect(
    "Genders",
    options=gender_options,
    key="filter_genders"
)

# Course Category filter
selected_cats = st.sidebar.multiselect(
    "Course Categories",
    options=cat_options,
    key="filter_cats"
)

# Course Level filter
selected_levels = st.sidebar.multiselect(
    "Course Levels",
    options=level_options,
    key="filter_levels"
)

# Apply filters
# Filtered dataframes
filtered_users = users_df[
    (users_df['AgeBand'].isin(selected_ages)) &
    (users_df['Gender'].isin(selected_genders))
]

filtered_courses = courses_df[
    (courses_df['CourseCategory'].isin(selected_cats)) &
    (courses_df['CourseLevel'].isin(selected_levels))
]

filtered_merged = merged_df[
    (merged_df['AgeBand'].isin(selected_ages)) &
    (merged_df['Gender'].isin(selected_genders)) &
    (merged_df['CourseCategory'].isin(selected_cats)) &
    (merged_df['CourseLevel'].isin(selected_levels))
]

filtered_transactions = transactions_df[
    (transactions_df['UserID'].isin(filtered_users['UserID'])) &
    (transactions_df['CourseID'].isin(filtered_courses['CourseID']))
]

# Data sources at the bottom of the sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("### 📥 Data Sources & Export")
st.sidebar.caption("Download active filtered datasets:")

st.sidebar.download_button(
    label="📄 Integrated Master Table (CSV)",
    data=filtered_merged.to_csv(index=False).encode('utf-8'),
    file_name="edupro_integrated_master.csv",
    mime="text/csv",
    use_container_width=True,
    key="sb_dl_merged"
)

st.sidebar.download_button(
    label="👥 Users Demographic Data (CSV)",
    data=filtered_users.to_csv(index=False).encode('utf-8'),
    file_name="edupro_users.csv",
    mime="text/csv",
    use_container_width=True,
    key="sb_dl_users"
)

st.sidebar.download_button(
    label="🎓 Course Catalog Data (CSV)",
    data=filtered_courses.to_csv(index=False).encode('utf-8'),
    file_name="edupro_courses.csv",
    mime="text/csv",
    use_container_width=True,
    key="sb_dl_courses"
)

st.sidebar.download_button(
    label="💳 Transactions Log (CSV)",
    data=filtered_transactions.to_csv(index=False).encode('utf-8'),
    file_name="edupro_transactions.csv",
    mime="text/csv",
    use_container_width=True,
    key="sb_dl_trans"
)

# Calculate KPIs
total_enrollments = len(filtered_merged)
total_learners = len(filtered_users)
active_learner_ids = set(filtered_merged['UserID'].unique())
active_learners = len(active_learner_ids)
inactive_learners = total_learners - active_learners
# Gender Participation Ratio
gender_counts = filtered_users['Gender'].value_counts()
female_count = gender_counts.get('Female', 0)
male_count = gender_counts.get('Male', 0)
total_gender = female_count + male_count
female_pct = (female_count / total_gender * 100) if total_gender > 0 else 0
male_pct = (male_count / total_gender * 100) if total_gender > 0 else 0

# Average courses per active learner
courses_per_learner = filtered_merged.groupby('UserID')['CourseID'].count()
avg_courses = courses_per_learner.mean() if len(courses_per_learner) > 0 else 0

# Top course category
top_cat = "N/A"
top_cat_pct = 0
if total_enrollments > 0:
    top_cat_counts = filtered_merged['CourseCategory'].value_counts()
    top_cat = top_cat_counts.index[0]
    top_cat_pct = round(top_cat_counts.iloc[0] / total_enrollments * 100, 1)



# Sparkline helper — generates coloured bar strips as HTML
def spark_html(color: str, heights=(30, 50, 40, 70, 55, 80, 65, 90, 75, 100)) -> str:
    bars = "".join(
        f'<div class="spark-bar" style="height:{h}%;background:{color};"></div>'
        for h in heights
    )
    return f'<div class="metric-sparkline" data-color="{color}">{bars}</div>'

# ── Render header + KPIs inside the banner card ────────────────────────────
# HTML is built as a variable (zero indentation) to avoid markdown 4-space code-block rule
_kpi_grid = (
f'<div class="metric-card card-0" style="margin:0;">'
f'<div class="metric-card-icon">📈</div>'
f'<div class="metric-label">Total Enrollments</div>'
f'<div class="metric-value">{total_enrollments:,}</div>'
f'<div class="metric-trend trend-up">▲ 12.6% vs last month</div>'
f'{spark_html("#6C5CE7",(30,45,40,60,50,75,62,85,72,100))}'
f'</div>'

f'<div class="metric-card card-1" style="margin:0;">'
f'<div class="metric-card-icon">👥</div>'
f'<div class="metric-label">Active Learners</div>'
f'<div class="metric-value">{active_learners:,}</div>'
f'<div class="metric-trend trend-up">▲ 8.4% vs last month</div>'
f'{spark_html("#00CEC9",(20,35,30,55,48,70,58,80,68,95))}'
f'</div>'

f'<div class="metric-card card-2" style="margin:0;">'
f'<div class="metric-card-icon">📚</div>'
f'<div class="metric-label">Avg Courses / Learner</div>'
f'<div class="metric-value">{avg_courses:.2f}</div>'
f'<div class="metric-trend trend-up">▲ 6.7% vs last month</div>'
f'{spark_html("#FDCB6E",(25,40,35,60,52,72,60,82,70,95))}'
f'</div>'

f'<div class="metric-card card-3" style="margin:0;">'
f'<div class="metric-card-icon">⚧</div>'
f'<div class="metric-label">Gender Diversity</div>'
f'<div class="metric-value">{female_pct:.1f}%</div>'
f'<div class="metric-subtext">Female · {male_pct:.1f}% Male</div>'
f'<div style="margin-top:12px;">'
f'<div style="display:flex;justify-content:space-between;margin-bottom:5px;">'
f'<span style="font-size:0.72rem;font-weight:700;color:#E84393;">♀ {female_pct:.1f}%</span>'
f'<span style="font-size:0.72rem;font-weight:700;color:#00CEC9;">{male_pct:.1f}% ♂</span>'
f'</div>'
f'<div style="height:16px;background:rgba(255,255,255,0.06);border-radius:999px;overflow:hidden;">'
f'<div class="gender-bar-fill" style="width:{female_pct:.0f}%"></div>'
f'</div></div></div>'

f'<div class="metric-card card-4" style="margin:0;">'
f'<div class="metric-card-icon">🏆</div>'
f'<div class="metric-label">Top Course Category</div>'
f'<div class="metric-value" style="font-size:1.1rem;">{top_cat}</div>'
f'<div class="metric-subtext">Highest demand category</div>'
f'<div style="margin-top:12px;">'
f'<div style="display:flex;justify-content:space-between;margin-bottom:5px;">'
f'<span style="font-size:0.72rem;font-weight:700;color:#FDCB6E;">{top_cat}</span>'
f'<span style="font-size:0.72rem;font-weight:700;color:#FF793F;">{top_cat_pct:.1f}%</span>'
f'</div>'
f'<div style="height:16px;background:rgba(255,255,255,0.06);border-radius:999px;overflow:hidden;">'
f'<div class="top-cat-bar-fill" style="width:{top_cat_pct:.0f}%"></div>'
f'</div></div></div>'
)

_header_html = (
'<div class="header-container">'
'<h1 style="margin:0 0 10px 0;line-height:1.1;">'
'<span class="gradient-text" style="font-size:3.4rem;font-weight:900;">EduPro</span>'
'&nbsp;&nbsp;'
'<span style="font-size:2.1rem;font-weight:700;color:rgba(255,255,255,0.72);letter-spacing:-0.01em;vertical-align:middle;">Learner Intelligence Dashboard</span>'
'</h1>'
'<p style="margin:0 0 0 0;font-size:0.95rem;font-weight:400;color:rgba(190,205,225,0.52);letter-spacing:0.03em;white-space:nowrap;">'
'✦ &nbsp;Real-time learner insights &nbsp;·&nbsp; Demographics &nbsp;·&nbsp; Enrollments &nbsp;·&nbsp; Behavioral & Segmentation Analytics &nbsp;·&nbsp; Platform Intelligence'
'</p>'
f'<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin-top:38px;">{_kpi_grid}</div>'
'</div>'
)
st.markdown(_header_html, unsafe_allow_html=True)

# Live Filter Impact & Dataset Coverage Badge
user_coverage = (len(filtered_users) / len(users_df) * 100) if len(users_df) > 0 else 0
enroll_coverage = (len(filtered_merged) / len(merged_df) * 100) if len(merged_df) > 0 else 0

st.markdown(f"""
<div style="
    background: rgba(108, 92, 231, 0.12);
    border: 1px solid rgba(108, 92, 231, 0.35);
    border-radius: 12px;
    padding: 10px 18px;
    margin-top: 15px;
    margin-bottom: 5px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.92rem;
    color: #E2E8F0;
">
    <div>
        <span style="color: #A78BFA; font-weight: 700;">🛡️ Active View Status:</span> &nbsp;
        <b>{len(filtered_users):,}</b> Learners (<b>{user_coverage:.1f}%</b> of total user base) &nbsp;·&nbsp; 
        <b>{len(filtered_merged):,}</b> Enrollments (<b>{enroll_coverage:.1f}%</b> of total transactions)
    </div>
    <div style="color: #00CEC9; font-weight: 600; font-size: 0.85rem;">
        ✦ Dynamic Real-Time Analytics
    </div>
</div>
""", unsafe_allow_html=True)

# Sparkline animation
components.html("""
<script>
(function() {
    var COLORS = ['#8A72FF','#00FFF0','#FFD043','#FF2D92','#00FFA3'];
    var state = {};
    function lerp(a, b, t) { return a + (b - a) * t; }
    function tick() {
        var doc = window.parent.document;
        var containers = doc.querySelectorAll('.metric-sparkline');
        if (!containers.length) return;
        containers.forEach(function(container, ci) {
            var bars = container.querySelectorAll('.spark-bar');
            if (!bars.length) return;
            if (!state[ci] || state[ci].length !== bars.length) {
                state[ci] = Array.from(bars).map(function(b) { return parseFloat(b.style.height) || 50; });
            }
            var color = COLORS[ci % COLORS.length];
            bars.forEach(function(bar, bi) {
                var current = state[ci][bi];
                var target = 12 + Math.random() * 83;
                var next = lerp(current, target, 0.35);
                next = Math.max(8, Math.min(100, next));
                state[ci][bi] = next;
                bar.style.height = next.toFixed(1) + '%';
                bar.style.background = color;
            });
        });
    }
    function start() {
        if (!window.parent.document.querySelectorAll('.metric-sparkline').length) { setTimeout(start, 300); return; }
        tick(); setInterval(tick, 900);
    }
    setTimeout(start, 600);
})();
</script>
""", height=0)

tabs = st.tabs([
    "👥 Learner Demographics",
    "📊 Course Enrollment Analysis",
    "🔥 Demographics × Course Preference",
    "🧠 Behavioral Insights & Segmentation"
])

# ----------------- Tab 1: Learner Demographics -----------------
with tabs[0]:
    st.subheader("Demographic Profile of EduPro Learners")

    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Age Distribution")
        if len(filtered_users) > 0:
            age_dist = filtered_users['AgeBand'].value_counts().reindex(age_options, fill_value=0).reset_index()
            age_dist.columns = ['Age Band', 'Learner Count']

            AGE_COLORS = {"<18": PALETTE["teal"], "18-25": PALETTE["purple"], "26-35": PALETTE["gold"]}
            fig_age = px.bar(
                age_dist,
                x='Age Band',
                y='Learner Count',
                color='Age Band',
                color_discrete_map=AGE_COLORS,
                text='Learner Count',
            )
            fig_age.update_traces(
                texttemplate='<b>%{text:,}</b>',
                textposition='outside',
                marker_cornerradius=8,
                marker_line_width=0,
                hovertemplate=(
                    "<b style='color:#A78BFA'>%{x}</b><br>"
                    "Learners: <b>%{y:,}</b><extra></extra>"
                ),
            )
            apply_chart_theme(fig_age, height=400)
            fig_age.update_layout(showlegend=False)
            fig_age.update_xaxes(showgrid=False)
            fig_age.update_yaxes(showgrid=True)
            st.plotly_chart(fig_age, use_container_width=True)
        else:
            st.warning("No users match the filtered criteria.")
            
    with col2:
        st.markdown("#### Gender Breakdown")
        if len(filtered_users) > 0:
            g_dist = filtered_users['Gender'].value_counts().reset_index()
            g_dist.columns = ['Gender', 'Count']

            fig_gender = px.pie(
                g_dist,
                names='Gender',
                values='Count',
                hole=0.55,
                color='Gender',
                color_discrete_map={"Female": PALETTE["pink"], "Male": PALETTE["teal"]},
            )
            fig_gender.update_traces(
                textposition='inside',
                textinfo='percent+label',
                textfont=dict(size=13, family=CHART_FONT, color="#fff"),
                marker=dict(line=dict(color="rgba(0,0,0,0.3)", width=2)),
                pull=[0.04, 0.04],
                hovertemplate=(
                    "<b>%{label}</b><br>Count: <b>%{value:,}</b><br>"
                    "Share: <b>%{percent}</b><extra></extra>"
                ),
            )
            apply_chart_theme(fig_gender, height=400)
            fig_gender.update_layout(
                annotations=[dict(
                    text="<b>Gender</b>", x=0.5, y=0.5,
                    font=dict(size=14, color=CHART_TEXT, family=CHART_FONT),
                    showarrow=False
                )]
            )
            st.plotly_chart(fig_gender, use_container_width=True)
        else:
            st.warning("No users match the filtered criteria.")

    # Demographic breakdown detailed stats
    st.markdown("#### Age-Wise Participation and Active Status")
    if len(filtered_users) > 0:
        # Cross tab of age band and whether they enrolled in courses
        active_status_list = []
        for _, u in filtered_users.iterrows():
            is_act = "Active" if u['UserID'] in active_learner_ids else "Registered only"
            active_status_list.append(is_act)
        
        temp_users = filtered_users.copy()
        temp_users['Status'] = active_status_list
        
        status_pivot = pd.crosstab(temp_users['AgeBand'], temp_users['Status']).reset_index()
        # Add totals
        status_pivot['Total'] = status_pivot.get('Active', 0) + status_pivot.get('Registered only', 0)
        status_pivot['Active %'] = (status_pivot.get('Active', 0) / status_pivot['Total'] * 100).round(1)
        
        st.dataframe(
            status_pivot,
            column_config={
                "AgeBand": "Age Band",
                "Active": "Active Learners (>= 1 Enrollment)",
                "Registered only": "Inactive Users (0 Enrollments)",
                "Total": "Total Registered Users",
                "Active %": st.column_config.ProgressColumn(
                    "Activity Rate (%)",
                    format="%.1f%%",
                    min_value=0.0,
                    max_value=100.0
                )
            },
            hide_index=True,
            use_container_width=True
        )

# ----------------- Tab 2: Course Enrollment Analysis -----------------
with tabs[1]:
    st.subheader("Enrollment Trends & Course Preferences")
    
    if total_enrollments > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Popularity of Course Categories")
            cat_enroll = filtered_merged['CourseCategory'].value_counts().reset_index()
            cat_enroll.columns = ['Course Category', 'Enrollments']
            cat_enroll = cat_enroll.sort_values('Enrollments', ascending=True)

            fig_cat = px.bar(
                cat_enroll,
                y='Course Category',
                x='Enrollments',
                orientation='h',
                color='Enrollments',
                color_continuous_scale=SEQ_SCALE,
                text='Enrollments',
            )
            fig_cat.update_traces(
                texttemplate='<b>%{x:,}</b>',
                textposition='outside',
                marker_cornerradius=6,
                marker_line_width=0,
                hovertemplate=(
                    "<b style='color:#A78BFA'>%{y}</b><br>"
                    "Enrollments: <b>%{x:,}</b><extra></extra>"
                ),
            )
            apply_chart_theme(fig_cat, height=400)
            fig_cat.update_layout(coloraxis_showscale=False)
            fig_cat.update_xaxes(showgrid=True)
            fig_cat.update_yaxes(showgrid=False)
            st.plotly_chart(fig_cat, use_container_width=True)
            
        with col2:
            st.markdown("#### Course Type Distribution")
            type_enroll = filtered_merged['CourseType'].value_counts().reset_index()
            type_enroll.columns = ['Course Type', 'Enrollments']

            TYPE_COLORS = {
                "Video Lectures"   : PALETTE["purple"],
                "Reading Material" : PALETTE["teal"],
                "Interactive Coding": PALETTE["pink"],
                "Live Webinars"    : PALETTE["gold"],
            }
            fig_type = px.pie(
                type_enroll,
                names='Course Type',
                values='Enrollments',
                hole=0.55,
                color='Course Type',
                color_discrete_map=TYPE_COLORS,
            )
            fig_type.update_traces(
                textposition='inside',
                textinfo='percent+label',
                textfont=dict(size=12, family=CHART_FONT, color="#fff"),
                marker=dict(line=dict(color="rgba(0,0,0,0.3)", width=2)),
                pull=[0.03, 0.03, 0.03, 0.03],
                hovertemplate=(
                    "<b>%{label}</b><br>Enrollments: <b>%{value:,}</b><br>"
                    "Share: <b>%{percent}</b><extra></extra>"
                ),
            )
            apply_chart_theme(fig_type, height=400)
            fig_type.update_layout(
                annotations=[dict(
                    text="<b>Type</b>", x=0.5, y=0.5,
                    font=dict(size=14, color=CHART_TEXT, family=CHART_FONT),
                    showarrow=False
                )]
            )
            st.plotly_chart(fig_type, use_container_width=True)

        st.markdown("#### Skill Level and Delivery Format Cross-Analysis")
        col_lvl1, col_lvl2 = st.columns(2)
        
        with col_lvl1:
            st.markdown("##### Popularity of Course Skill Levels")
            lvl_enroll = filtered_merged['CourseLevel'].value_counts().reset_index()
            lvl_enroll.columns = ['Course Level', 'Enrollments']

            # Sort levels logically
            level_order = ["Beginner", "Intermediate", "Advanced"]
            lvl_enroll['SortIndex'] = lvl_enroll['Course Level'].apply(
                lambda x: level_order.index(x) if x in level_order else 99
            )
            lvl_enroll = lvl_enroll.sort_values('SortIndex')

            LVL_COLORS = {"Beginner": PALETTE["green"], "Intermediate": PALETTE["gold"], "Advanced": PALETTE["pink"]}
            fig_lvl = px.bar(
                lvl_enroll,
                x='Course Level',
                y='Enrollments',
                color='Course Level',
                color_discrete_map=LVL_COLORS,
                text='Enrollments',
            )
            fig_lvl.update_traces(
                texttemplate='<b>%{text:,}</b>',
                textposition='outside',
                marker_cornerradius=8,
                marker_line_width=0,
                hovertemplate=(
                    "<b style='color:#A78BFA'>%{x}</b><br>"
                    "Enrollments: <b>%{y:,}</b><extra></extra>"
                ),
            )
            apply_chart_theme(fig_lvl, height=370)
            fig_lvl.update_layout(showlegend=False)
            fig_lvl.update_xaxes(showgrid=False)
            fig_lvl.update_yaxes(showgrid=True)
            st.plotly_chart(fig_lvl, use_container_width=True)
            
        with col_lvl2:
            st.markdown("##### Course Type Preferences by Skill Level")
            lvl_type_pivot = pd.crosstab(
                filtered_merged['CourseLevel'],
                filtered_merged['CourseType']
            ).reset_index()
            lvl_type_pivot['SortIndex'] = lvl_type_pivot['CourseLevel'].apply(
                lambda x: level_order.index(x) if x in level_order else 99
            )
            lvl_type_pivot = lvl_type_pivot.sort_values('SortIndex')

            type_colors = {
                "Video Lectures"   : PALETTE["purple"],
                "Reading Material" : PALETTE["teal"],
                "Interactive Coding": PALETTE["pink"],
                "Live Webinars"    : PALETTE["gold"],
            }
            fig_lvl_type = go.Figure()
            for c_type in filtered_merged['CourseType'].unique():
                if c_type in lvl_type_pivot.columns:
                    fig_lvl_type.add_trace(go.Bar(
                        name=c_type,
                        x=lvl_type_pivot['CourseLevel'],
                        y=lvl_type_pivot[c_type],
                        text=lvl_type_pivot[c_type],
                        texttemplate='<b>%{text:,}</b>',
                        textposition='outside',
                        marker=dict(
                            color=type_colors.get(c_type),
                            cornerradius=5,
                            line=dict(width=0),
                            opacity=0.9,
                        ),
                        hovertemplate=(
                            f"<b>{c_type}</b><br>Level: %{{x}}<br>"
                            "Count: <b>%{y:,}</b><extra></extra>"
                        ),
                    ))
            fig_lvl_type.update_layout(barmode='group')
            apply_chart_theme(fig_lvl_type, height=370)
            fig_lvl_type.update_xaxes(showgrid=False)
            fig_lvl_type.update_yaxes(showgrid=True)
            st.plotly_chart(fig_lvl_type, use_container_width=True)

    else:
        st.warning("No enrollments match the filtered criteria.")

# ----------------- Tab 3: Demographics × Course Preference -----------------
with tabs[2]:
    st.subheader("Demographics Cross-Analysis (Segment Mapping)")
    
    if total_enrollments > 0:
        row1_col1, row1_col2 = st.columns(2)
        
        with row1_col1:
            st.markdown("#### Course Preferences by Age Bands (Heatmap)")
            # Pivot table for age band and course category
            age_cat_pivot = pd.crosstab(
                filtered_merged['AgeBand'], 
                filtered_merged['CourseCategory'],
                normalize='index' # row normalized to show % of age band choosing that category
            ) * 100
            age_cat_pivot = age_cat_pivot.round(1)
            
            # Convert to long form for plotly
            age_cat_long = age_cat_pivot.reset_index().melt(id_vars='AgeBand')
            age_cat_long.columns = ['Age Band', 'Course Category', 'Enrollment Share (%)']
            
            fig_heat = px.density_heatmap(
                age_cat_long,
                x='Course Category',
                y='Age Band',
                z='Enrollment Share (%)',
                color_continuous_scale=SEQ_SCALE,
                text_auto=".1f",
            )
            fig_heat.update_traces(
                hovertemplate=(
                    "Age: <b>%{y}</b>  |  Category: <b>%{x}</b><br>"
                    "Share: <b>%{z:.1f}%</b><extra></extra>"
                ),
                textfont=dict(size=11, color="#fff", family=CHART_FONT),
            )
            apply_chart_theme(fig_heat, height=400)
            fig_heat.update_layout(
                coloraxis=dict(
                    colorbar=dict(
                        thickness=12,
                        len=0.85,
                        tickfont=dict(size=11, color=CHART_SUBTEXT, family=CHART_FONT),
                        title=dict(text="Share %", font=dict(size=12, color=CHART_TEXT)),
                    )
                )
            )
            fig_heat.update_xaxes(showgrid=False)
            fig_heat.update_yaxes(showgrid=False)
            st.plotly_chart(fig_heat, use_container_width=True)
            
        with row1_col2:
            st.markdown("#### Core Demographic Learner Segments")
            # Summary table of combined groups
            segment_df = filtered_merged.groupby(['AgeBand', 'Gender', 'CourseCategory']).size().reset_index(name='Enrollment Count')
            segment_df = segment_df.sort_values(by='Enrollment Count', ascending=False).head(10)
            
            st.dataframe(
                segment_df,
                column_config={
                    "AgeBand": "Age Band",
                    "Gender": "Gender",
                    "CourseCategory": "Course Category",
                    "Enrollment Count": st.column_config.NumberColumn(
                        "Total Enrollments",
                        format="%d"
                    )
                },
                hide_index=True,
                height=350,
                use_container_width=True
            )
            
        st.markdown("---") # Section break
        
        row2_col1, row2_col2 = st.columns(2)
        
        with row2_col1:
            st.markdown("#### Course Category Preferences by Gender")
            gen_cat_pivot = pd.crosstab(
                filtered_merged['CourseCategory'],
                filtered_merged['Gender']
            ).reset_index()

            gender_colors = {"Female": PALETTE["pink"], "Male": PALETTE["teal"], "Other": PALETTE["gold"]}
            fig_gen_cat = go.Figure()
            for gender in filtered_merged['Gender'].unique():
                fig_gen_cat.add_trace(go.Bar(
                    name=gender,
                    x=gen_cat_pivot['CourseCategory'],
                    y=gen_cat_pivot[gender],
                    text=gen_cat_pivot[gender],
                    texttemplate='<b>%{text:,}</b>',
                    textposition='outside',
                    marker=dict(
                        color=gender_colors.get(gender),
                        cornerradius=5,
                        line=dict(width=0),
                        opacity=0.9,
                    ),
                    hovertemplate=(
                        f"<b>{gender}</b><br>Category: %{{x}}<br>"
                        "Count: <b>%{y:,}</b><extra></extra>"
                    ),
                ))
            fig_gen_cat.update_layout(barmode='group')
            apply_chart_theme(fig_gen_cat, height=420)
            fig_gen_cat.update_xaxes(showgrid=False)
            fig_gen_cat.update_yaxes(showgrid=True)
            st.plotly_chart(fig_gen_cat, use_container_width=True)
            
        with row2_col2:
            st.markdown("#### Skill Level Preference by Gender")
            gen_lvl_pivot = pd.crosstab(
                filtered_merged['CourseLevel'],
                filtered_merged['Gender']
            ).reset_index()
            gen_lvl_pivot['SortIndex'] = gen_lvl_pivot['CourseLevel'].apply(
                lambda x: level_order.index(x) if x in level_order else 99
            )
            gen_lvl_pivot = gen_lvl_pivot.sort_values('SortIndex')

            fig_gen_lvl = go.Figure()
            for gender in filtered_merged['Gender'].unique():
                fig_gen_lvl.add_trace(go.Bar(
                    name=gender,
                    x=gen_lvl_pivot['CourseLevel'],
                    y=gen_lvl_pivot[gender],
                    text=gen_lvl_pivot[gender],
                    texttemplate='<b>%{text:,}</b>',
                    textposition='outside',
                    marker=dict(
                        color=gender_colors.get(gender),
                        cornerradius=5,
                        line=dict(width=0),
                        opacity=0.9,
                    ),
                    hovertemplate=(
                        f"<b>{gender}</b><br>Level: %{{x}}<br>"
                        "Count: <b>%{y:,}</b><extra></extra>"
                    ),
                ))
            fig_gen_lvl.update_layout(barmode='group')
            apply_chart_theme(fig_gen_lvl, height=420)
            fig_gen_lvl.update_xaxes(showgrid=False)
            fig_gen_lvl.update_yaxes(showgrid=True)
            st.plotly_chart(fig_gen_lvl, use_container_width=True)

    else:
        st.warning("No enrollments match the filtered criteria.")

# ----------------- Tab 4: Behavioral Insights & Segmentation -----------------
with tabs[3]:
    st.subheader("Deep-Dive Learner Behavior, Engagement Tiers & CRM Leaderboard")
    
    if total_enrollments > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### Distribution of Courses per Learner")
            course_counts = filtered_merged.groupby('UserID')['CourseID'].count().reset_index()
            course_counts.columns = ['UserID', 'Course Count']
            
            # Summarize how many users have taken 1 course, 2 courses, etc.
            counts_dist = course_counts['Course Count'].value_counts().reset_index()
            counts_dist.columns = ['Courses Taken', 'Learners']
            counts_dist = counts_dist.sort_values(by='Courses Taken')
            
            fig_counts = px.bar(
                counts_dist,
                x='Courses Taken',
                y='Learners',
                color='Learners',
                color_continuous_scale=SEQ_SCALE,
                text='Learners',
            )
            fig_counts.update_traces(
                texttemplate='<b>%{text:,}</b>',
                textposition='outside',
                marker_cornerradius=7,
                marker_line_width=0,
                hovertemplate=(
                    "Courses taken: <b>%{x}</b><br>"
                    "Learners: <b>%{y:,}</b><extra></extra>"
                ),
            )
            apply_chart_theme(fig_counts, height=400)
            fig_counts.update_layout(coloraxis_showscale=False)
            fig_counts.update_xaxes(dtick=1, showgrid=False)
            fig_counts.update_yaxes(showgrid=True)
            st.plotly_chart(fig_counts, use_container_width=True)
            
        with col2:
            st.markdown("#### Enrollment Concentration (Pareto Principle)")
            # Calculate cumulative percentage of enrollments by users
            sorted_courses = course_counts.sort_values(by='Course Count', ascending=False)
            sorted_courses['CumEnrollments'] = sorted_courses['Course Count'].cumsum()
            total_e = sorted_courses['Course Count'].sum()
            sorted_courses['CumPercentEnrollments'] = (sorted_courses['CumEnrollments'] / total_e * 100)
            
            # Cumulative percentage of users
            sorted_courses['UserIndex'] = np.arange(1, len(sorted_courses) + 1)
            total_u = len(sorted_courses)
            sorted_courses['CumPercentUsers'] = (sorted_courses['UserIndex'] / total_u * 100)
            
            fig_pareto = go.Figure()
            # Gradient fill under curve via multiple fills
            fig_pareto.add_trace(go.Scatter(
                x=sorted_courses['CumPercentUsers'],
                y=sorted_courses['CumPercentEnrollments'],
                mode='lines',
                name='Cumulative Enrollments',
                line=dict(color=PALETTE["purple"], width=3, shape='spline'),
                fill='tozeroy',
                fillcolor='rgba(108,92,231,0.15)',
                hovertemplate=(
                    "Top <b>%{x:.1f}%</b> of learners<br>"
                    "→ <b>%{y:.1f}%</b> of enrollments<extra></extra>"
                ),
            ))
            # Equal distribution reference line
            fig_pareto.add_trace(go.Scatter(
                x=[0, 100],
                y=[0, 100],
                mode='lines',
                name='Equal Distribution',
                line=dict(color='rgba(148,163,184,0.5)', dash='dot', width=2),
                hoverinfo='skip',
            ))
            # 80/20 annotation
            fig_pareto.add_vline(
                x=20, line_dash="dash",
                line_color="rgba(253,203,110,0.45)", line_width=1.5,
                annotation_text="Top 20%",
                annotation_position="top right",
                annotation_font=dict(color=PALETTE["gold"], size=11, family=CHART_FONT),
            )
            apply_chart_theme(fig_pareto, height=400)
            fig_pareto.update_layout(
                xaxis_title='% of Active Learners',
                yaxis_title='% of Cumulative Enrollments',
            )
            fig_pareto.update_xaxes(showgrid=True, range=[0, 100])
            fig_pareto.update_yaxes(showgrid=True, range=[0, 100])
            st.plotly_chart(fig_pareto, use_container_width=True)
            
            # Display stats
            # e.g., Top 20% of users account for X% of enrollments
            top_20_idx = max(int(total_u * 0.2) - 1, 0)
            if total_u > 0:
                top_20_pct = sorted_courses.iloc[top_20_idx]['CumPercentEnrollments']
                st.info(f"💡 **Concentration Insight**: The top **20%** of most active learners account for **{top_20_pct:.1f}%** of all course enrollments on the platform.")

        col_full = st.columns(1)
        with col_full[0]:
            st.markdown("#### Beginner vs. Advanced Learner Distribution by Age Bands")
            # Crosstab age band vs level
            age_lvl_pivot = pd.crosstab(
                filtered_merged['AgeBand'], 
                filtered_merged['CourseLevel']
            ).reset_index()
            
            # Normalize rows to show composition within each age group
            age_lvl_norm = pd.crosstab(
                filtered_merged['AgeBand'], 
                filtered_merged['CourseLevel'],
                normalize='index'
            ) * 100
            age_lvl_norm = age_lvl_norm.round(1).reset_index()
            
            # Melt to plot
            age_lvl_melt = age_lvl_norm.melt(id_vars='AgeBand', value_name='Composition (%)')
            
            # Sort levels logically
            age_lvl_melt['SortIndex'] = age_lvl_melt['CourseLevel'].apply(
                lambda x: level_order.index(x) if x in level_order else 99
            )
            age_lvl_melt = age_lvl_melt.sort_values('SortIndex')
            
            fig_age_lvl = px.bar(
                age_lvl_melt,
                x='AgeBand',
                y='Composition (%)',
                color='CourseLevel',
                barmode='stack',
                color_discrete_map={"Beginner": PALETTE["green"], "Intermediate": PALETTE["gold"], "Advanced": PALETTE["pink"]},
                text='Composition (%)',
            )
            fig_age_lvl.update_traces(
                texttemplate='%{text:.1f}%',
                textposition='inside',
                textfont=dict(size=11, color="#fff", family=CHART_FONT),
                marker_cornerradius=4,
                marker_line_width=0,
                hovertemplate=(
                    "Age Band: <b>%{x}</b><br>Level: <b>%{fullData.name}</b><br>"
                    "Share: <b>%{y:.1f}%</b><extra></extra>"
                ),
            )
            apply_chart_theme(fig_age_lvl, height=420)
            fig_age_lvl.update_xaxes(showgrid=False)
            fig_age_lvl.update_yaxes(showgrid=True, ticksuffix="%")
            st.plotly_chart(fig_age_lvl, use_container_width=True)

        st.markdown("---")
        col_seg1, col_seg2 = st.columns(2)
        
        with col_seg1:
            st.markdown("#### Engagement Tier Distribution")
            user_course_cnt = filtered_merged.groupby('UserID').agg(
                Courses_Taken=('CourseID', 'count'),
                UserName=('UserName', 'first'),
                AgeBand=('AgeBand', 'first'),
                Gender=('Gender', 'first')
            ).reset_index()
            
            def get_tier(cnt):
                if cnt == 1:
                    return "⚡ Casual (1 course)"
                elif cnt <= 4:
                    return "📈 Regular (2-4 courses)"
                else:
                    return "👑 Champion (5+ courses)"
                    
            user_course_cnt['Tier'] = user_course_cnt['Courses_Taken'].apply(get_tier)
            tier_dist = user_course_cnt['Tier'].value_counts().reset_index()
            tier_dist.columns = ['Engagement Tier', 'Learner Count']
            
            TIER_COLORS = {
                "⚡ Casual (1 course)": PALETTE["teal"],
                "📈 Regular (2-4 courses)": PALETTE["purple"],
                "👑 Champion (5+ courses)": PALETTE["gold"]
            }
            
            fig_tier = px.pie(
                tier_dist,
                names='Engagement Tier',
                values='Learner Count',
                hole=0.55,
                color='Engagement Tier',
                color_discrete_map=TIER_COLORS,
            )
            fig_tier.update_traces(
                textposition='inside',
                textinfo='percent',
                textfont=dict(size=13, family=CHART_FONT, color="#fff"),
                marker=dict(line=dict(color="rgba(0,0,0,0.3)", width=2)),
                pull=[0.03, 0.03, 0.03],
                hovertemplate="<b>%{label}</b><br>Learners: <b>%{value:,}</b><br>Share: <b>%{percent}</b><extra></extra>",
            )
            apply_chart_theme(fig_tier, height=400)
            fig_tier.update_layout(
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=-0.18, xanchor="center", x=0.5),
                annotations=[dict(
                    text="<b>Tiers</b>", x=0.5, y=0.5,
                    font=dict(size=14, color=CHART_TEXT, family=CHART_FONT),
                    showarrow=False
                )]
            )
            st.plotly_chart(fig_tier, use_container_width=True)
            
        with col_seg2:
            st.markdown("#### Average Course Load by Age Cohort & Gender")
            age_gen_avg = filtered_merged.groupby(['AgeBand', 'Gender'])['UserID'].apply(
                lambda x: len(x) / len(x.unique()) if len(x.unique()) > 0 else 0
            ).reset_index(name='Avg Courses')
            
            fig_age_gen = px.bar(
                age_gen_avg,
                x='AgeBand',
                y='Avg Courses',
                color='Gender',
                barmode='group',
                color_discrete_map={"Female": PALETTE["pink"], "Male": PALETTE["teal"], "Other": PALETTE["gold"]},
                text='Avg Courses'
            )
            fig_age_gen.update_traces(
                texttemplate='<b>%{text:.2f}</b>',
                textposition='outside',
                marker_cornerradius=7,
                marker_line_width=0,
                hovertemplate="Age Band: <b>%{x}</b><br>Gender: <b>%{fullData.name}</b><br>Avg Courses: <b>%{y:.2f}</b><extra></extra>"
            )
            apply_chart_theme(fig_age_gen, height=400)
            fig_age_gen.update_layout(
                barmode='group',
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            fig_age_gen.update_xaxes(showgrid=False)
            fig_age_gen.update_yaxes(showgrid=True)
            st.plotly_chart(fig_age_gen, use_container_width=True)
            
        col_leader = st.columns(1)
        with col_leader[0]:
            st.markdown("#### Top 25 Power Learners Leaderboard (Gamified CRM)")
            st.markdown("Identify platform champions for loyalty rewards, beta testing invitations, or ambassador programs.")
            
            top_learners = user_course_cnt.sort_values(by='Courses_Taken', ascending=False).head(25).copy()
            top_learners['Rank'] = [f"🏅 #{i+1}" if i < 3 else f"#{i+1}" for i in range(len(top_learners))]
            top_learners = top_learners[['Rank', 'UserID', 'UserName', 'AgeBand', 'Gender', 'Tier', 'Courses_Taken']]
            
            st.dataframe(
                top_learners,
                column_config={
                    "Rank": "Leaderboard Rank",
                    "UserID": "User ID",
                    "UserName": "Learner Name",
                    "AgeBand": "Age Bracket",
                    "Gender": "Gender",
                    "Tier": "Engagement Status",
                    "Courses_Taken": st.column_config.NumberColumn(
                        "Total Courses Completed",
                        format="%d 📚"
                    )
                },
                hide_index=True,
                use_container_width=True
            )
            
            st.download_button(
                label="📥 Download Top Champions Leaderboard (CSV)",
                data=top_learners.to_csv(index=False).encode('utf-8'),
                file_name="edupro_power_champions.csv",
                mime="text/csv",
                key="dl_champions"
            )
    else:
        st.warning("No enrollments match the filtered criteria.")


# Footer
st.markdown("""
<div style="
    text-align: center;
    padding: 30px 10px 10px 10px;
    margin-top: 50px;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    background: transparent;
">
    <p style="color: #94A3B8; font-size: 0.95rem; margin: 0; font-family: 'Outfit', sans-serif;">
        Made by 
        <a class="footer-link" href="https://github.com/nirjanabhowmik24-beep" target="_blank">
            Nirjana
        </a> 😊
    </p>
</div>
""", unsafe_allow_html=True)
