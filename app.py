"""
ROBI – AI Resume Screening Assistant
Smart Hiring Starts with Smarter Screening.
A full-stack AI recruitment prototype using TF-IDF, Cosine Similarity, and NLP.
Visual 1-to-1 match with the ROBI Web Dashboard Preview.
Supports: File Uploads (PDF, DOCX, TXT, MD), Direct Manual Text Paste,
Persistent Disk Saving (saved_data/session.json), Interactive ROBI Mascot, and Candidate Ranking.
"""
import html
import json
import os
import time
import streamlit as st
import streamlit.components.v1 as components

# Resilient imports with pure Python fallbacks (Bypasses Windows Application Control DLL blocks)
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except (ImportError, Exception):
    pd = None
    PANDAS_AVAILABLE = False

try:
    import plotly.express as px
    PLOTLY_AVAILABLE = True
except (ImportError, Exception):
    px = None
    PLOTLY_AVAILABLE = False

from modules.resume_parser import extract_text_from_file, extract_candidate_name
from modules.skill_extractor import extract_skills, SKILL_DATABASE
from modules.matching_engine import screen_resumes
from modules.report_generator import generate_csv_report

# ------------------------------------------------------------------
# PAGE CONFIG (Collapsed sidebar so top navbar matches web preview)
# ------------------------------------------------------------------
st.set_page_config(
    page_title="ROBI – AI Resume Screening Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

SESSION_FILE = os.path.join(os.path.dirname(__file__), "saved_data", "session.json")

PRESET_JOBS = {
    "AI Full-Stack Python": {
        "title": "Senior AI & Full-Stack Python Engineer",
        "description": (
            "We are looking for an innovative Full-Stack Python & AI Developer to architect scalable "
            "web applications and integrate intelligent NLP and machine learning models. You will build "
            "FastAPI microservices, modern React interfaces, deploy containerized apps with Docker, "
            "and collaborate across agile engineering teams."
        ),
        "required_skills": ["Python", "React", "FastAPI", "Machine Learning", "Docker", "SQL", "Git", "Problem Solving"],
        "preferred_skills": ["TypeScript", "PostgreSQL", "NLP", "AWS", "Communication", "Scikit-learn"]
    },
    "Data Scientist / ML": {
        "title": "Data Scientist & Machine Learning Engineer",
        "description": (
            "Join our analytics team to design predictive models, perform large-scale data analysis "
            "using Python, Pandas, and Scikit-learn, build NLP pipelines, and present actionable "
            "insights with clear data visualizations."
        ),
        "required_skills": ["Python", "Machine Learning", "Scikit-learn", "Pandas", "NumPy", "SQL", "Data Analysis"],
        "preferred_skills": ["Deep Learning", "PyTorch", "TensorFlow", "NLP", "Power BI", "Tableau", "AWS"]
    },
    "Frontend React Engineer": {
        "title": "Senior Frontend React & TypeScript Engineer",
        "description": (
            "Craft crisp, accessible, responsive user interfaces using React, TypeScript, HTML, and CSS. "
            "Collaborate closely with designers and backend API teams to ship fast SaaS dashboards."
        ),
        "required_skills": ["React", "JavaScript", "TypeScript", "HTML", "CSS", "Git", "Communication"],
        "preferred_skills": ["Next.js", "Node.js", "Docker", "Agile", "Problem Solving"]
    }
}


def save_session_to_file() -> bool:
    """Persist session state (job description, candidate queue, and screened results) to disk."""
    try:
        data = {
            "job_data": st.session_state.get("job_data", {}),
            "candidates": st.session_state.get("candidates", []),
            "screened": st.session_state.get("screened", [])
        }
        os.makedirs(os.path.dirname(SESSION_FILE), exist_ok=True)
        with open(SESSION_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Error saving session: {e}")
        return False


def load_session_from_file():
    """Load previously saved session state from disk if available."""
    try:
        if os.path.exists(SESSION_FILE):
            with open(SESSION_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading session: {e}")
    return None


def load_sample_candidates_list():
    """Load default pre-configured test resumes from sample_data folder."""
    sample_dir = os.path.join(os.path.dirname(__file__), "sample_data")
    sample_candidates = []
    sample_files = ["sample_resume_1.txt", "sample_resume_2.txt", "sample_resume_3.txt"]
    for sf in sample_files:
        path = os.path.join(sample_dir, sf)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
                sample_candidates.append({
                    "name": extract_candidate_name(content, sf),
                    "filename": sf,
                    "raw_text": content,
                    "file_size": len(content.encode("utf-8")),
                    "source_type": "SAMPLE",
                    "status": "review",
                    "reviewer_notes": ""
                })
    return sample_candidates


# ------------------------------------------------------------------
# GLOBAL CSS (Exact 1-to-1 Pastel Lavender & Crisp White SaaS Theme)
# ------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@500;700&display=swap');

:root {
    --robi-purple: #7c3aed;
    --robi-indigo: #4f46e5;
    --robi-border: #e9d5ff;
    --robi-text: #0f172a;
    --robi-muted: #475569;
}

/* Force crisp light pastel canvas regardless of OS dark mode */
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif !important;
    background: linear-gradient(180deg, #faf8ff 0%, #f8fafc 45%, #f5f3ff 100%) !important;
    color: #0f172a !important;
}

/* Tighten top padding & hide default Streamlit deploy chrome */
[data-testid="stHeader"] {
    background: rgba(255, 255, 255, 0.0) !important;
    height: 1rem !important;
}
#MainMenu, footer { visibility: hidden; }
.block-container {
    max-width: 1260px !important;
    padding-top: 1.25rem !important;
    padding-bottom: 3rem !important;
}

/* Text readability enforcement */
h1, h2, h3, h4, h5, h6, p, label, span, div {
    color: inherit;
}
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {
    color: #334155;
}

/* Styled Inputs & Selectboxes */
.stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #0f172a !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 12px !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #9333ea !important;
    box-shadow: 0 0 0 2px rgba(147, 51, 234, 0.16) !important;
}

/* File uploader crisp pastel dashed box */
[data-testid="stFileUploaderDropzone"] {
    background: #ffffff !important;
    border: 2px dashed #d8b4fe !important;
    border-radius: 20px !important;
    padding: 1.25rem !important;
}
[data-testid="stFileUploaderDropzone"]:hover {
    border-color: #9333ea !important;
    background: #faf5ff !important;
}

/* Primary Buttons (Purple-Indigo Gradient matching React CTAs) */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #7c3aed 0%, #4f46e5 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 14px !important;
    font-weight: 700 !important;
    padding: 0.55rem 1.15rem !important;
    box-shadow: 0 6px 18px -4px rgba(124, 58, 237, 0.35) !important;
    transition: all 0.2s ease !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 10px 24px -4px rgba(124, 58, 237, 0.45) !important;
}

/* Secondary Buttons (Crisp White Pill/Rounded matching React Secondary CTAs) */
.stButton > button[kind="secondary"] {
    background: #ffffff !important;
    color: #334155 !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 14px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1rem !important;
    transition: all 0.2s ease !important;
}
.stButton > button[kind="secondary"]:hover {
    background: #faf5ff !important;
    color: #6d28d9 !important;
    border-color: #c4b5fd !important;
}

/* Download Button */
.stDownloadButton > button {
    background: linear-gradient(135deg, #7c3aed 0%, #4f46e5 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 14px !important;
    font-weight: 700 !important;
    box-shadow: 0 6px 18px -4px rgba(124, 58, 237, 0.32) !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #ffffff !important;
    padding: 6px !important;
    border-radius: 16px !important;
    border: 1px solid #e9d5ff !important;
    gap: 6px !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 11px !important;
    font-weight: 700 !important;
    font-size: 0.84rem !important;
    color: #475569 !important;
    padding: 8px 14px !important;
}
.stTabs [aria-selected="true"] {
    background: #7c3aed !important;
    color: #ffffff !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    display: none !important;
}

/* Expanders */
[data-testid="stExpander"] {
    background: #ffffff !important;
    border: 1px solid #e9d5ff !important;
    border-radius: 18px !important;
    overflow: hidden !important;
}

/* Top Navbar Shell */
.robi-navbar-shell {
    background: rgba(255, 255, 255, 0.94);
    border: 1px solid #ede9fe;
    border-radius: 20px;
    padding: 12px 20px;
    margin-bottom: 20px;
    box-shadow: 0 4px 20px -6px rgba(124, 58, 237, 0.10);
}
.robi-brand-wrap {
    display: flex;
    align-items: center;
    gap: 11px;
}
.robi-brand-icon {
    width: 42px;
    height: 42px;
    border-radius: 14px;
    background: linear-gradient(135deg, #7c3aed, #4f46e5);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 21px;
    color: #ffffff;
    box-shadow: 0 6px 14px -3px rgba(124, 58, 237, 0.35);
    flex-shrink: 0;
}
.robi-brand-title {
    font-size: 1.15rem;
    font-weight: 900;
    color: #0f172a;
    letter-spacing: -0.02em;
    line-height: 1.1;
}
.robi-brand-badge {
    display: inline-block;
    background: #f3e8ff;
    color: #7c3aed;
    font-size: 0.65rem;
    font-weight: 800;
    padding: 2px 7px;
    border-radius: 7px;
    text-transform: uppercase;
    margin-left: 6px;
    vertical-align: middle;
}
.robi-brand-tagline {
    font-size: 0.72rem;
    color: #64748b;
    font-weight: 500;
    margin-top: 2px;
}

/* Hero Banner Container */
.robi-hero-card {
    background: linear-gradient(135deg, #f3e8ff 0%, #eef2ff 52%, #ffffff 100%);
    border: 1px solid #e9d5ff;
    border-radius: 28px;
    padding: 34px 36px;
    box-shadow: 0 12px 36px -14px rgba(124, 58, 237, 0.14);
}
.robi-kicker {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 13px;
    border-radius: 999px;
    background: rgba(243, 232, 255, 0.9);
    border: 1px solid #ddd6fe;
    color: #6b21a8;
    font-size: 0.78rem;
    font-weight: 700;
    margin-bottom: 16px;
}
.robi-hero-h1 {
    font-size: clamp(2rem, 3.3vw, 3rem);
    font-weight: 900;
    color: #0f172a;
    line-height: 1.12;
    letter-spacing: -0.03em;
    margin: 0 0 16px 0;
}
.robi-hero-grad {
    background: linear-gradient(90deg, #7c3aed 0%, #4f46e5 55%, #6b21a8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.robi-hero-sub {
    font-size: 1.02rem;
    color: #475569;
    line-height: 1.65;
    max-width: 560px;
    margin: 0 0 20px 0;
}
.robi-hero-checks {
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    margin-top: 16px;
    font-size: 0.8rem;
    color: #475569;
    font-weight: 600;
}
.robi-hero-checks span b {
    color: #10b981;
    margin-right: 4px;
}

/* Page Sub-Header Banner (Screening / Candidates / About / Viva) */
.robi-page-banner {
    background: linear-gradient(90deg, rgba(243, 232, 255, 0.78) 0%, rgba(238, 242, 255, 0.72) 100%);
    border: 1px solid #e9d5ff;
    border-radius: 24px;
    padding: 24px 28px;
    margin-bottom: 22px;
}
.robi-page-title {
    font-size: 1.75rem;
    font-weight: 900;
    color: #0f172a;
    margin: 0 0 6px 0;
    letter-spacing: -0.02em;
}
.robi-page-desc {
    font-size: 0.9rem;
    color: #475569;
    margin: 0;
    line-height: 1.55;
}

/* Glass KPI Cards */
.robi-kpi-card {
    background: rgba(255, 255, 255, 0.95);
    border: 1px solid #e9d5ff;
    border-radius: 24px;
    padding: 22px 18px;
    text-align: center;
    box-shadow: 0 8px 26px -10px rgba(124, 58, 237, 0.11);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.robi-kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 14px 32px -10px rgba(124, 58, 237, 0.18);
}
.robi-kpi-icon {
    width: 48px;
    height: 48px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    margin: 0 auto 12px auto;
}
.robi-kpi-val {
    font-size: 2.05rem;
    font-weight: 900;
    color: #0f172a;
    line-height: 1.1;
    font-variant-numeric: tabular-nums;
}
.robi-kpi-lbl {
    font-size: 0.72rem;
    font-weight: 700;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-top: 6px;
}

/* Feature Cards (3x2 grid) */
.robi-feature-card {
    background: rgba(255, 255, 255, 0.95);
    border: 1px solid #e9d5ff;
    border-radius: 24px;
    padding: 24px;
    min-height: 185px;
    box-shadow: 0 8px 24px -10px rgba(124, 58, 237, 0.09);
    margin-bottom: 16px;
}
.robi-feature-icon {
    width: 46px;
    height: 46px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 21px;
    margin-bottom: 14px;
}
.robi-feature-title {
    font-size: 1rem;
    font-weight: 800;
    color: #1e293b;
    margin: 0 0 8px 0;
}
.robi-feature-desc {
    font-size: 0.85rem;
    color: #475569;
    line-height: 1.55;
    margin: 0;
}

/* White Section Cards */
.robi-white-card {
    background: #ffffff;
    border: 1px solid #e9d5ff;
    border-radius: 24px;
    padding: 22px 24px;
    box-shadow: 0 6px 20px -8px rgba(124, 58, 237, 0.08);
    margin-bottom: 16px;
}

/* Queue Row Card */
.robi-queue-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 14px;
    border-radius: 16px;
    border: 1px solid #e2e8f0;
    background: #f8fafc;
    margin-bottom: 8px;
}
.robi-avatar {
    width: 38px;
    height: 38px;
    border-radius: 12px;
    background: #f3e8ff;
    color: #6d28d9;
    font-weight: 800;
    font-size: 0.95rem;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

/* Skill Chips */
.chip {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 8px;
    font-size: 0.74rem;
    font-weight: 700;
    margin: 2px 4px 4px 0;
}
.chip-purple { background: #f3e8ff; color: #6b21a8; border: 1px solid #e9d5ff; }
.chip-green  { background: #ecfdf5; color: #047857; border: 1px solid #a7f3d0; }
.chip-rose   { background: #fff1f2; color: #be123c; border: 1px solid #fecdd3; }
.chip-amber  { background: #fffbeb; color: #b45309; border: 1px solid #fde68a; }
.chip-indigo { background: #eef2ff; color: #4338ca; border: 1px solid #c7d2fe; }

/* Candidate Ranking Card */
.robi-cand-card {
    background: #ffffff;
    border: 1px solid #e9d5ff;
    border-radius: 24px;
    padding: 22px 24px;
    box-shadow: 0 8px 24px -10px rgba(124, 58, 237, 0.10);
    margin-bottom: 14px;
}
.robi-rank-badge {
    width: 44px;
    height: 44px;
    border-radius: 14px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    font-size: 1rem;
    flex-shrink: 0;
}
.rank-1 { background: linear-gradient(135deg, #fef08a, #f59e0b); color: #78350f; }
.rank-2 { background: linear-gradient(135deg, #e2e8f0, #94a3b8); color: #1e293b; }
.rank-3 { background: linear-gradient(135deg, #fed7aa, #ea580c); color: #ffffff; }
.rank-n { background: #f3e8ff; color: #6d28d9; }

.robi-bar-track {
    width: 100%;
    height: 9px;
    background: #f1f5f9;
    border-radius: 999px;
    overflow: hidden;
    margin-top: 5px;
}
.robi-bar-fill {
    height: 100%;
    border-radius: 999px;
}

.robi-save-toast {
    background: #ecfdf5;
    border: 1px solid #a7f3d0;
    color: #065f46;
    border-radius: 14px;
    padding: 11px 16px;
    font-size: 0.84rem;
    font-weight: 700;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------
# CUTE ANIMATED ROBI MASCOT (Exact 3D-Gradient SVG Mirror of React)
# ------------------------------------------------------------------
def render_robi_svg(mood: str = "welcome", message: str = None, size: str = "hero", show_bubble: bool = True):
    """Renders the exact 3D-gradient animated ROBI SVG inside components.html (no markdown corruption)."""
    messages = {
        "welcome": ("👋", "Hey there! I'm ROBI, your AI recruitment buddy! Let's discover amazing talent together!"),
        "upload": ("📂", "Yay! New candidate input detected and saved. Let's take a look!"),
        "analyzing": ("⚙️", "Reading resumes, extracting skills, and calculating match scores..."),
        "completed": ("🌟", "Awesome! Screening completed. Your candidate report is ready!"),
        "empty": ("💡", "Ready when you are! Upload or paste resumes and let's get started!")
    }
    icon_emoji, default_msg = messages.get(mood, messages["welcome"])
    display_msg = html.escape(message or default_msg)

    if size == "hero":
        w, h, iframe_h = 240, 280, (375 if show_bubble else 300)
    elif size == "md":
        w, h, iframe_h = 135, 160, (235 if show_bubble else 175)
    else:
        w, h, iframe_h = 100, 120, (190 if show_bubble else 135)

    # Eyes expression matching RobiMascot.tsx
    if mood == "completed":
        eyes_svg = """
        <g>
            <path d="M 66 88 Q 78 72 90 88" fill="none" stroke="#38bdf8" stroke-width="5" stroke-linecap="round" class="eye-glow"/>
            <path d="M 110 88 Q 122 72 134 88" fill="none" stroke="#38bdf8" stroke-width="5" stroke-linecap="round" class="eye-glow"/>
        </g>"""
    elif mood == "upload":
        eyes_svg = """
        <g>
            <circle cx="78" cy="85" r="14" fill="url(#robiEyeGlow)" class="eye-glow"/>
            <polygon points="78,74 81,81 88,81 82,86 85,93 78,89 71,93 74,86 68,81 75,81" fill="#ffffff"/>
            <circle cx="122" cy="85" r="14" fill="url(#robiEyeGlow)" class="eye-glow"/>
            <polygon points="122,74 125,81 132,81 126,86 129,93 122,89 115,93 118,86 112,81 119,81" fill="#ffffff"/>
        </g>"""
    elif mood == "empty":
        eyes_svg = """
        <g>
            <ellipse cx="76" cy="84" rx="11" ry="13" fill="url(#robiEyeGlow)" class="eye-glow"/>
            <circle cx="74" cy="81" r="4.5" fill="#ffffff"/>
            <ellipse cx="124" cy="86" rx="9" ry="11" fill="url(#robiEyeGlow)" class="eye-glow"/>
            <circle cx="122" cy="84" r="3.5" fill="#ffffff"/>
        </g>"""
    elif mood == "analyzing":
        eyes_svg = """
        <g>
            <ellipse cx="82" cy="85" rx="12" ry="12" fill="url(#robiEyeGlow)" class="eye-glow"/>
            <circle cx="85" cy="83" r="4" fill="#ffffff"/>
            <ellipse cx="126" cy="85" rx="12" ry="12" fill="url(#robiEyeGlow)" class="eye-glow"/>
            <circle cx="129" cy="83" r="4" fill="#ffffff"/>
        </g>"""
    else:
        eyes_svg = """
        <g class="blink-eyes">
            <ellipse cx="78" cy="85" rx="12" ry="13" fill="url(#robiEyeGlow)" class="eye-glow"/>
            <circle cx="75" cy="81" r="4.5" fill="#ffffff"/>
            <circle cx="82" cy="88" r="2" fill="#ffffff" opacity="0.8"/>
            <ellipse cx="122" cy="85" rx="12" ry="13" fill="url(#robiEyeGlow)" class="eye-glow"/>
            <circle cx="119" cy="81" r="4.5" fill="#ffffff"/>
            <circle cx="126" cy="88" r="2" fill="#ffffff" opacity="0.8"/>
        </g>"""

    mouth_svg = (
        '<path d="M 91 101 Q 100 114 109 101" fill="#f43f5e" stroke="#fb7185" stroke-width="2" stroke-linecap="round"/>'
        if mood == "completed"
        else '<path d="M 93 103 Q 100 110 107 103" fill="none" stroke="#38bdf8" stroke-width="2.5" stroke-linecap="round"/>'
    )

    laser_svg = (
        '<g class="scan-beam"><rect x="52" y="80" width="96" height="2.5" fill="#38bdf8" opacity="0.9"/></g>'
        if mood == "analyzing" else ""
    )

    ring_html = (
        '<div class="holo-ring"></div>' if mood == "analyzing" else ""
    )

    sparkle_html = (
        '<div class="celebrate-sparkle">✨</div>' if mood == "completed" else ""
    )

    core_color = "#818cf8" if mood == "analyzing" else ("#10b981" if mood == "completed" else "#38bdf8")
    bot_anim_class = "bot-jump" if mood == "completed" else "bot-float"
    arm_wave_class = "wave-arm" if mood in ("welcome", "upload") else ""
    arm_transform = 'transform="rotate(-18 167 142)"' if mood in ("welcome", "upload") else ""

    bubble_html = f"""
    <div class="bubble-wrap">
        <div class="bubble">
            <span>{icon_emoji}</span> {display_msg}
            <div class="bubble-tail"></div>
        </div>
    </div>
    """ if show_bubble else ""

    html_code = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
* {{ box-sizing: border-box; }}
html, body {{
    margin: 0;
    padding: 0;
    background: transparent !important;
    font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
    overflow: hidden;
}}
.stage {{
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 4px;
}}
.bubble-wrap {{
    margin-bottom: 12px;
    max-width: 390px;
}}
.bubble {{
    position: relative;
    background: rgba(255, 255, 255, 0.96);
    border: 1px solid #ddd6fe;
    border-radius: 18px;
    padding: 11px 16px;
    box-shadow: 0 8px 22px -6px rgba(124, 58, 237, 0.16);
    color: #334155;
    font-size: 13.5px;
    font-weight: 600;
    line-height: 1.4;
    text-align: center;
}}
.bubble-tail {{
    position: absolute;
    bottom: -7px;
    left: 50%;
    transform: translateX(-50%) rotate(45deg);
    width: 12px;
    height: 12px;
    background: #ffffff;
    border-right: 1px solid #ddd6fe;
    border-bottom: 1px solid #ddd6fe;
}}
.bot-box {{
    position: relative;
    width: {w}px;
    height: {h}px;
    display: flex;
    align-items: center;
    justify-content: center;
}}
.bot-float {{ animation: floatBot 3.6s ease-in-out infinite; }}
.bot-jump  {{ animation: jumpBot 1.2s ease-in-out infinite; }}
.blink-eyes {{ transform-origin: 100px 85px; animation: blink 4.2s infinite; }}
.eye-glow {{ animation: glow 2.4s ease-in-out infinite; }}
.wave-arm {{ transform-origin: 165px 155px; animation: wave 1.6s ease-in-out infinite; }}
.scan-beam {{ animation: scan 1.7s ease-in-out infinite; }}
.holo-ring {{
    position: absolute;
    inset: 2px;
    border-radius: 50%;
    border: 2px dashed rgba(129, 140, 248, 0.55);
    animation: spin 6s linear infinite;
    pointer-events: none;
}}
.celebrate-sparkle {{
    position: absolute;
    top: -4px;
    right: 6px;
    font-size: 26px;
    animation: bounce 1s infinite;
}}
.shadow {{
    width: {int(w * 0.68)}px;
    height: 12px;
    border-radius: 999px;
    background: rgba(79, 70, 229, 0.13);
    filter: blur(4px);
    margin-top: 2px;
}}
@keyframes floatBot {{
    0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
    50% {{ transform: translateY(-8px) rotate(1deg); }}
}}
@keyframes jumpBot {{
    0%, 100% {{ transform: translateY(0px); }}
    35% {{ transform: translateY(-15px); }}
    60% {{ transform: translateY(0px); }}
    80% {{ transform: translateY(-6px); }}
}}
@keyframes blink {{
    0%, 92%, 100% {{ transform: scaleY(1); }}
    96% {{ transform: scaleY(0.1); }}
}}
@keyframes glow {{
    0%, 100% {{ filter: drop-shadow(0 0 3px #38bdf8); }}
    50% {{ filter: drop-shadow(0 0 8px #818cf8); }}
}}
@keyframes wave {{
    0%, 100% {{ transform: rotate(0deg); }}
    25%, 65% {{ transform: rotate(16deg); }}
    45%, 85% {{ transform: rotate(-10deg); }}
}}
@keyframes scan {{
    0%, 100% {{ transform: translateY(-18px); opacity: 0.15; }}
    50% {{ transform: translateY(22px); opacity: 0.9; }}
}}
@keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
@keyframes bounce {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-6px); }} }}
</style>
</head>
<body>
<div class="stage">
    {bubble_html}
    <div class="bot-box {bot_anim_class}">
        {ring_html}
        {sparkle_html}
        <svg viewBox="0 0 200 240" width="{w}" height="{h}" fill="none" xmlns="http://www.w3.org/2000/svg" style="filter: drop-shadow(0 12px 20px rgba(99, 102, 241, 0.22));">
            <defs>
                <linearGradient id="robiBodyGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#ffffff"/>
                    <stop offset="45%" stop-color="#f5f3ff"/>
                    <stop offset="100%" stop-color="#e0e7ff"/>
                </linearGradient>
                <linearGradient id="robiHeadGrad" x1="20%" y1="0%" x2="80%" y2="100%">
                    <stop offset="0%" stop-color="#ffffff"/>
                    <stop offset="60%" stop-color="#f3e8ff"/>
                    <stop offset="100%" stop-color="#ddd6fe"/>
                </linearGradient>
                <linearGradient id="robiVisorGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" stop-color="#1e1b4b"/>
                    <stop offset="100%" stop-color="#0f172a"/>
                </linearGradient>
                <linearGradient id="robiEyeGlow" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#38bdf8"/>
                    <stop offset="100%" stop-color="#818cf8"/>
                </linearGradient>
                <linearGradient id="robiEarAccents" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#c084fc"/>
                    <stop offset="100%" stop-color="#818cf8"/>
                </linearGradient>
                <linearGradient id="robiAntennaTip" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#67e8f9"/>
                    <stop offset="100%" stop-color="#38bdf8"/>
                </linearGradient>
            </defs>
            <rect x="97" y="16" width="6" height="24" rx="3" fill="#cbd5e1"/>
            <circle cx="100" cy="16" r="8" fill="url(#robiAntennaTip)" class="eye-glow"/>
            <circle cx="98" cy="14" r="2.5" fill="#ffffff" opacity="0.85"/>
            <rect x="25" y="72" width="12" height="26" rx="6" fill="url(#robiEarAccents)"/>
            <rect x="163" y="72" width="12" height="26" rx="6" fill="url(#robiEarAccents)"/>
            <rect x="32" y="36" width="136" height="100" rx="46" fill="url(#robiHeadGrad)" stroke="#c4b5fd" stroke-width="3.5"/>
            <ellipse cx="65" cy="50" rx="16" ry="6" fill="#ffffff" opacity="0.65" transform="rotate(-15 65 50)"/>
            <rect x="48" y="56" width="104" height="62" rx="28" fill="url(#robiVisorGrad)" stroke="#475569" stroke-width="1.5"/>
            {laser_svg}
            {eyes_svg}
            <ellipse cx="60" cy="104" rx="7" ry="3.5" fill="#f472b6" opacity="0.68"/>
            <ellipse cx="140" cy="104" rx="7" ry="3.5" fill="#f472b6" opacity="0.68"/>
            {mouth_svg}
            <rect x="88" y="136" width="24" height="12" rx="4" fill="#cbd5e1"/>
            <rect x="48" y="145" width="104" height="76" rx="32" fill="url(#robiBodyGrad)" stroke="#c4b5fd" stroke-width="3"/>
            <circle cx="100" cy="178" r="15" fill="#f3e8ff" stroke="#a855f7" stroke-width="2"/>
            <circle cx="100" cy="178" r="8" fill="{core_color}"/>
            <path d="M 96 178 L 104 178 M 100 174 L 100 182" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>
            <g>
                <rect x="25" y="152" width="16" height="34" rx="8" fill="url(#robiHeadGrad)" stroke="#c4b5fd" stroke-width="2"/>
                <circle cx="33" cy="190" r="7" fill="url(#robiEarAccents)"/>
            </g>
            <g class="{arm_wave_class}">
                <rect x="159" y="142" width="16" height="36" rx="8" fill="url(#robiHeadGrad)" stroke="#c4b5fd" stroke-width="2" {arm_transform}/>
                <circle cx="167" cy="180" r="7" fill="url(#robiEarAccents)" {arm_transform}/>
            </g>
        </svg>
    </div>
    <div class="shadow"></div>
</div>
</body>
</html>"""
    components.html(html_code, height=iframe_h)


# ------------------------------------------------------------------
# SESSION STATE INITIALIZATION (Restores saved_data/session.json)
# ------------------------------------------------------------------
saved_session = load_session_from_file()

if "job_data" not in st.session_state:
    if saved_session and saved_session.get("job_data"):
        st.session_state.job_data = saved_session["job_data"]
    else:
        st.session_state.job_data = dict(PRESET_JOBS["AI Full-Stack Python"])

if "candidates" not in st.session_state:
    if saved_session and saved_session.get("candidates"):
        st.session_state.candidates = saved_session["candidates"]
    else:
        st.session_state.candidates = load_sample_candidates_list()

if "screened" not in st.session_state:
    if saved_session and saved_session.get("screened"):
        st.session_state.screened = saved_session["screened"]
    elif st.session_state.candidates:
        st.session_state.screened = screen_resumes(st.session_state.job_data, st.session_state.candidates)
    else:
        st.session_state.screened = []

if "active_tab" not in st.session_state:
    st.session_state.active_tab = "home"

if "robi_mood" not in st.session_state:
    st.session_state.robi_mood = "welcome"

if "save_toast" not in st.session_state:
    st.session_state.save_toast = None


def set_toast(msg: str):
    st.session_state.save_toast = msg


# ------------------------------------------------------------------
# TOP NAVIGATION BAR (Matches React Web App Header 1-to-1)
# ------------------------------------------------------------------
screened_count = len(st.session_state.screened)
active_tab = st.session_state.active_tab

st.markdown('<div class="robi-navbar-shell">', unsafe_allow_html=True)
nav_brand, nav_1, nav_2, nav_3, nav_4, nav_5, nav_action = st.columns([2.6, 0.9, 1.1, 1.35, 1.25, 1.05, 1.25])

with nav_brand:
    st.markdown("""
    <div class="robi-brand-wrap">
        <div class="robi-brand-icon">🤖</div>
        <div>
            <div>
                <span class="robi-brand-title">ROBI</span>
                <span class="robi-brand-badge">AI Assistant</span>
            </div>
            <div class="robi-brand-tagline">Smart Hiring Starts with Smarter Screening</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with nav_1:
    if st.button("🏠 Home", type="primary" if active_tab == "home" else "secondary", use_container_width=True, key="nav_home"):
        st.session_state.active_tab = "home"
        st.session_state.robi_mood = "welcome"
        st.rerun()

with nav_2:
    if st.button("📂 Screening", type="primary" if active_tab == "screening" else "secondary", use_container_width=True, key="nav_screening"):
        st.session_state.active_tab = "screening"
        st.session_state.robi_mood = "upload" if st.session_state.candidates else "empty"
        st.rerun()

with nav_3:
    cand_label = f"🏆 Candidates ({screened_count})" if screened_count else "🏆 Candidates"
    if st.button(cand_label, type="primary" if active_tab == "ranking" else "secondary", use_container_width=True, key="nav_ranking"):
        st.session_state.active_tab = "ranking"
        st.session_state.robi_mood = "completed" if screened_count else "empty"
        st.rerun()

with nav_4:
    if st.button("ℹ️ About Project", type="primary" if active_tab == "about" else "secondary", use_container_width=True, key="nav_about"):
        st.session_state.active_tab = "about"
        st.rerun()

with nav_5:
    if st.button("🎓 Viva Prep", type="primary" if active_tab == "viva" else "secondary", use_container_width=True, key="nav_viva"):
        st.session_state.active_tab = "viva"
        st.rerun()

with nav_action:
    if st.button("🔄 Load Samples", type="secondary", use_container_width=True, key="nav_samples"):
        st.session_state.job_data = dict(PRESET_JOBS["AI Full-Stack Python"])
        st.session_state.candidates = load_sample_candidates_list()
        st.session_state.screened = screen_resumes(st.session_state.job_data, st.session_state.candidates)
        save_session_to_file()
        st.session_state.robi_mood = "welcome"
        set_toast("Reloaded and saved 3 college sample resumes!")
        st.rerun()

st.markdown('</div>', unsafe_allow_html=True)

# Show toast notification once if set
if st.session_state.save_toast:
    toast_msg = html.escape(st.session_state.save_toast)
    st.markdown(f"""
    <div class="robi-save-toast">
        <span>✅ {toast_msg}</span>
        <span style="background:#d1fae5;color:#047857;padding:3px 9px;border-radius:999px;font-size:0.7rem;">SAVED TO DISK</span>
    </div>
    """, unsafe_allow_html=True)
    st.session_state.save_toast = None


# ==================================================================
# VIEW 1: HOME (Exact 1-to-1 Mirror of React Preview)
# ==================================================================
if active_tab == "home":
    hero_left, hero_right = st.columns([1.35, 1.0], gap="large")

    with hero_left:
        st.markdown("""
        <div class="robi-hero-card">
            <div class="robi-kicker">✨ AI-Powered Resume Screening Engine</div>
            <h1 class="robi-hero-h1">
                Find Your Next Great Hire with <span class="robi-hero-grad">Intelligent AI</span>
            </h1>
            <p class="robi-hero-sub">
                Meet <strong>ROBI</strong>, your cute, intelligent recruitment assistant.
                Analyze resumes, discover matching candidate skills with TF-IDF vectorization,
                and simplify hiring with zero demographic bias.
            </p>
            <div class="robi-hero-checks">
                <span><b>✓</b> TF-IDF &amp; Cosine Similarity</span>
                <span><b>✓</b> 70+ Skill Dictionary</span>
                <span><b>✓</b> 100% Offline &amp; Private</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
        cta1, cta2, cta3 = st.columns([1.25, 1.25, 1.1])
        with cta1:
            if st.button("✨ Start Screening Now →", type="primary", use_container_width=True, key="hero_start"):
                st.session_state.active_tab = "screening"
                st.session_state.robi_mood = "upload"
                st.rerun()
        with cta2:
            if st.button("🔄 Load 3 College Samples", type="secondary", use_container_width=True, key="hero_samples"):
                st.session_state.job_data = dict(PRESET_JOBS["AI Full-Stack Python"])
                st.session_state.candidates = load_sample_candidates_list()
                st.session_state.screened = screen_resumes(st.session_state.job_data, st.session_state.candidates)
                save_session_to_file()
                st.session_state.robi_mood = "welcome"
                set_toast("Loaded & analyzed 3 college benchmark resumes!")
                st.rerun()
        with cta3:
            if st.button("🏆 View Leaderboard", type="secondary", use_container_width=True, key="hero_board"):
                st.session_state.active_tab = "ranking"
                st.session_state.robi_mood = "completed"
                st.rerun()

    with hero_right:
        # Interactive ROBI Mood Switcher right above mascot
        mood_cols = st.columns(5)
        mood_items = [
            ("welcome", "👋 Welcome"),
            ("upload", "✨ Upload"),
            ("analyzing", "⚙️ Scan"),
            ("completed", "🎉 Done"),
            ("empty", "👀 Curious")
        ]
        for idx, (m_key, m_lbl) in enumerate(mood_items):
            with mood_cols[idx]:
                if st.button(
                    m_lbl,
                    type="primary" if st.session_state.robi_mood == m_key else "secondary",
                    use_container_width=True,
                    key=f"mood_btn_{m_key}"
                ):
                    st.session_state.robi_mood = m_key
                    st.rerun()

        render_robi_svg(mood=st.session_state.robi_mood, size="hero", show_bubble=True)

    # Calculate Live Dashboard KPIs
    all_skills = set()
    for c in st.session_state.screened:
        all_skills.update(c.get("extracted_skills", []))
    avg_score = round(
        sum(c.get("overall_score", 0) for c in st.session_state.screened) / screened_count
    ) if screened_count > 0 else 0

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    # 4 Live KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    kpi_items = [
        (k1, "📤", "#f3e8ff", "#7c3aed", f"{len(st.session_state.candidates)}", "Total Resumes Screened"),
        (k2, "🏆", "#eef2ff", "#4f46e5", f"{screened_count}", "Candidates Analyzed"),
        (k3, "📊", "#ecfdf5", "#059669", f"{avg_score}%", "Average Match Score"),
        (k4, "🧩", "#fdf2f8", "#db2777", f"{len(all_skills)}", "Unique Skills Detected"),
    ]
    for col, icon, bg, fg, val, lbl in kpi_items:
        with col:
            st.markdown(f"""
            <div class="robi-kpi-card">
                <div class="robi-kpi-icon" style="background:{bg};color:{fg};">{icon}</div>
                <div class="robi-kpi-val">{val}</div>
                <div class="robi-kpi-lbl">{lbl}</div>
            </div>
            """, unsafe_allow_html=True)

    # Core Features Section (6 Crisp White Feature Cards matching React)
    st.markdown("""
    <div style="text-align:center;max-width:680px;margin:40px auto 22px auto;">
        <h2 style="font-size:1.75rem;font-weight:900;color:#0f172a;margin:0 0 8px 0;">
            Engineered for Smarter, Fairer Recruitment
        </h2>
        <p style="font-size:0.92rem;color:#475569;margin:0;">
            Everything you need for rapid candidate evaluation and academic demonstration.
        </p>
    </div>
    """, unsafe_allow_html=True)

    features = [
        ("📄", "#eff6ff", "#2563eb", "Smart Resume Parsing",
         "Instant text extraction from PDF, DOCX, and TXT files plus direct manual text paste with clean whitespace normalization."),
        ("🧠", "#f3e8ff", "#7c3aed", "AI-Powered Matching",
         "Mathematical TF-IDF vectorization and cosine similarity measures contextual narrative alignment with job requirements."),
        ("🔍", "#fffbeb", "#d97706", "Skill Gap Detection",
         "Explicitly pinpoints verified skills versus missing requirements to guide focused recruiter interviews."),
        ("🏆", "#eef2ff", "#4f46e5", "Candidate Ranking",
         "Ranks applicants objectively with a transparent formula: (70% TF-IDF Similarity) + (30% Required Skill Coverage)."),
        ("📥", "#ecfdf5", "#059669", "Instant Reports & Persistence",
         "Auto-saves every job description and candidate to disk and exports structured CSV sheets in 1 click."),
        ("🛡️", "#fff1f2", "#e11d48", "Privacy & Decision Support",
         "100% local processing with zero demographic parsing (gender, age, photo). Functions strictly as human decision support."),
    ]
    for row_start in (0, 3):
        fcols = st.columns(3)
        for offset in range(3):
            icon, bg, fg, title, desc = features[row_start + offset]
            with fcols[offset]:
                st.markdown(f"""
                <div class="robi-feature-card">
                    <div class="robi-feature-icon" style="background:{bg};color:{fg};">{icon}</div>
                    <h3 class="robi-feature-title">{title}</h3>
                    <p class="robi-feature-desc">{desc}</p>
                </div>
                """, unsafe_allow_html=True)


# ==================================================================
# VIEW 2: SCREENING (Exact 1-to-1 Mirror with Any Input + Auto-Save)
# ==================================================================
elif active_tab == "screening":
    h_left, h_right = st.columns([3.5, 1.0])
    with h_left:
        st.markdown("""
        <div class="robi-page-banner">
            <h2 class="robi-page-title">Resume Screening &amp; Analysis Engine</h2>
            <p class="robi-page-desc">
                Configure your target job description, upload multiple resumes (PDF, DOCX, TXT) or paste candidate text directly,
                and let ROBI compute TF-IDF vectors, skill coverage, and candidate rankings. Everything saves automatically to disk.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with h_right:
        render_robi_svg(mood="upload" if st.session_state.candidates else "empty", size="md", show_bubble=False)

    col_left, col_right = st.columns([5, 7], gap="large")

    # LEFT COLUMN: Target Job Description Card + Role Presets
    with col_left:
        st.markdown('<div class="robi-white-card">', unsafe_allow_html=True)
        st.markdown("#### 📄 Target Job Description")

        preset_choice = st.selectbox(
            "Load a Role Preset",
            options=["Custom / Current"] + list(PRESET_JOBS.keys()),
            key="preset_selector"
        )
        if preset_choice != "Custom / Current":
            if st.button(f"Apply Preset: {preset_choice}", type="secondary", use_container_width=True, key="apply_preset_btn"):
                st.session_state.job_data = dict(PRESET_JOBS[preset_choice])
                save_session_to_file()
                set_toast(f"Loaded and saved preset: {preset_choice}")
                st.rerun()

        job_title = st.text_input("Job Title", value=st.session_state.job_data.get("title", ""), key="jd_title_input")
        job_desc = st.text_area(
            "Job Description & Responsibilities",
            value=st.session_state.job_data.get("description", ""),
            height=155,
            key="jd_desc_input"
        )

        # Render current required skills visually as purple chips
        current_req_skills = st.session_state.job_data.get("required_skills", [])
        if current_req_skills:
            chips_html = "".join(f'<span class="chip chip-purple">{html.escape(s)}</span>' for s in current_req_skills)
            st.markdown(f"<div style='margin:6px 0 8px 0;'>{chips_html}</div>", unsafe_allow_html=True)

        req_skills_str = st.text_input(
            f"Required Skills ({len(current_req_skills)}) — Comma Separated",
            value=", ".join(current_req_skills),
            key="jd_req_input"
        )
        pref_skills_str = st.text_input(
            "Preferred Skills (Optional) — Comma Separated",
            value=", ".join(st.session_state.job_data.get("preferred_skills", [])),
            key="jd_pref_input"
        )

        # Keep live edits synced in session state
        st.session_state.job_data["title"] = job_title
        st.session_state.job_data["description"] = job_desc
        st.session_state.job_data["required_skills"] = [s.strip() for s in req_skills_str.split(",") if s.strip()]
        st.session_state.job_data["preferred_skills"] = [s.strip() for s in pref_skills_str.split(",") if s.strip()]

        if st.button("💾 Save Target Job Description", type="secondary", use_container_width=True, key="save_jd_btn"):
            save_session_to_file()
            set_toast(f'Target Job "{job_title}" saved permanently!')
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # RIGHT COLUMN: Flexible Input Tabs + Candidate Queue + Run Screening
    with col_right:
        input_tabs = st.tabs(["📁 Upload Files (PDF / DOCX / TXT)", "✍️ Type or Paste Resume Text", "⚡ College Samples"])

        # TAB 1: Multi-format File Upload
        with input_tabs[0]:
            uploaded_files = st.file_uploader(
                "Drag and drop resumes here, or browse any file (.PDF, .DOCX, .TXT, .MD)",
                type=["pdf", "docx", "txt", "md"],
                accept_multiple_files=True,
                key="resume_file_uploader"
            )
            if uploaded_files:
                added = 0
                for uf in uploaded_files:
                    if not any(c.get("filename") == uf.name for c in st.session_state.candidates):
                        content = extract_text_from_file(uf.name, uf.read())
                        cand_name = extract_candidate_name(content, uf.name)
                        st.session_state.candidates.insert(0, {
                            "name": cand_name,
                            "filename": uf.name,
                            "raw_text": content,
                            "file_size": uf.size,
                            "source_type": uf.name.split(".")[-1].upper(),
                            "status": "review",
                            "reviewer_notes": ""
                        })
                        added += 1
                if added > 0:
                    save_session_to_file()
                    st.session_state.robi_mood = "upload"
                    set_toast(f"Added and saved {added} resume file(s) to queue!")
                    st.rerun()

        # TAB 2: Direct Manual Text / Paste Input
        with input_tabs[1]:
            with st.form("manual_resume_form", clear_on_submit=True):
                st.markdown("**Direct Manual Resume Entry** *(Saves instantly to disk)*")
                manual_name = st.text_input("Candidate Full Name", placeholder="e.g. John Doe, Samantha Reed...")
                manual_text = st.text_area(
                    "Resume Content / Work Experience / Projects *",
                    placeholder="Paste any resume text, LinkedIn bio, work history, education, or technical projects here...",
                    height=140
                )
                manual_skills = st.text_input(
                    "Known Skills (Optional, Comma Separated)",
                    placeholder="e.g. Python, React, Machine Learning, Docker, SQL, Git"
                )
                submitted = st.form_submit_button("💾 Save Candidate to Queue", type="primary", use_container_width=True)
                if submitted:
                    if not manual_text.strip():
                        st.warning("Please type or paste resume content before saving.")
                    else:
                        cand_name = manual_name.strip() or extract_candidate_name(manual_text, "Manual_Candidate.txt")
                        combined_text = manual_text.strip()
                        if manual_skills.strip():
                            combined_text += f"\nTECHNICAL SKILLS: {manual_skills.strip()}"
                        st.session_state.candidates.insert(0, {
                            "name": cand_name,
                            "filename": f"{cand_name.replace(' ', '_')}_Manual.txt",
                            "raw_text": combined_text,
                            "file_size": len(combined_text.encode("utf-8")),
                            "source_type": "MANUAL",
                            "status": "review",
                            "reviewer_notes": ""
                        })
                        save_session_to_file()
                        st.session_state.robi_mood = "upload"
                        set_toast(f'Candidate "{cand_name}" saved to queue!')
                        st.rerun()

        # TAB 3: Pre-Configured College Samples
        with input_tabs[2]:
            st.markdown("**Load Benchmark College Demonstration Resumes**")
            st.caption("Includes Alex Rivera (Senior AI Full-Stack), Priya Sharma (Data Scientist), and David Kim (Frontend React).")
            if st.button("⚡ Load & Save 3 College Samples", type="secondary", use_container_width=True, key="tab_load_samples"):
                st.session_state.candidates = load_sample_candidates_list()
                st.session_state.screened = screen_resumes(st.session_state.job_data, st.session_state.candidates)
                save_session_to_file()
                st.session_state.robi_mood = "upload"
                set_toast("Loaded and saved 3 college sample candidates!")
                st.rerun()

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

        # Candidate Queue Panel
        st.markdown('<div class="robi-white-card">', unsafe_allow_html=True)
        q_head, q_b1, q_b2, q_b3 = st.columns([2.4, 0.9, 0.9, 0.8])
        with q_head:
            st.markdown(f"#### Candidate Resume Queue ({len(st.session_state.candidates)} Loaded)")
            st.caption("Saved locally in saved_data/session.json & ready to match")
        with q_b1:
            if st.button("💾 Save All", type="secondary", use_container_width=True, key="q_save_all"):
                save_session_to_file()
                set_toast("All candidates and target job description saved to disk!")
                st.rerun()
        with q_b2:
            if st.button("🔄 Samples", type="secondary", use_container_width=True, key="q_samples"):
                st.session_state.candidates = load_sample_candidates_list()
                save_session_to_file()
                set_toast("Reloaded 3 sample candidates!")
                st.rerun()
        with q_b3:
            if st.button("🗑️ Clear", type="secondary", use_container_width=True, key="q_clear"):
                st.session_state.candidates = []
                st.session_state.screened = []
                save_session_to_file()
                st.session_state.robi_mood = "empty"
                set_toast("Candidate queue cleared.")
                st.rerun()

        if not st.session_state.candidates:
            st.info("No resumes in queue yet. Upload files above, paste resume text in the second tab, or click Samples.")
        else:
            for idx, c in enumerate(st.session_state.candidates):
                src = str(c.get("source_type", "FILE")).upper()
                badge_cls = "chip-amber" if src == "MANUAL" else "chip-indigo"
                skills_detected = extract_skills(c.get("raw_text", ""))
                kb_size = round(c.get("file_size", len(c.get("raw_text", ""))) / 1024, 1)
                safe_name = html.escape(c.get("name", "Unknown"))
                safe_file = html.escape(c.get("filename", ""))
                initial = html.escape(c.get("name", "U")[0].upper())

                r_info, r_del = st.columns([6.2, 0.9])
                with r_info:
                    st.markdown(f"""
                    <div class="robi-queue-row">
                        <div style="display:flex;align-items:center;gap:12px;min-width:0;">
                            <div class="robi-avatar">{initial}</div>
                            <div style="min-width:0;">
                                <div style="font-weight:800;font-size:0.86rem;color:#0f172a;">{safe_name}</div>
                                <div style="font-size:0.74rem;color:#64748b;margin-top:2px;">
                                    {safe_file} · <span class="chip {badge_cls}" style="padding:1px 6px;font-size:0.66rem;margin:0;">{html.escape(src)}</span> · {kb_size} KB
                                </div>
                            </div>
                        </div>
                        <span class="chip chip-green" style="margin:0;white-space:nowrap;">{len(skills_detected)} skills</span>
                    </div>
                    """, unsafe_allow_html=True)
                with r_del:
                    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
                    if st.button("🗑️", key=f"del_cand_{idx}", help=f"Remove {c.get('name', 'candidate')}", use_container_width=True):
                        st.session_state.candidates.pop(idx)
                        save_session_to_file()
                        st.rerun()

        # Primary AI Screening Execution CTA
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        run_disabled = len(st.session_state.candidates) == 0
        if st.button(
            f"✨ START AI SCREENING ({len(st.session_state.candidates)} Resumes)",
            type="primary",
            use_container_width=True,
            disabled=run_disabled,
            key="start_screening_cta"
        ):
            progress_bar = st.progress(0, text="🤖 ROBI: Reading resumes and parsing documents...")
            steps = [
                (25, "🤖 ROBI: Extracting recognized candidate skills..."),
                (55, "🤖 ROBI: Vectorizing corpus with TF-IDF..."),
                (85, "🤖 ROBI: Computing Cosine Similarity and skill coverage..."),
                (100, "🤖 ROBI: Ranking top candidates...")
            ]
            for pct, label in steps:
                time.sleep(0.28)
                progress_bar.progress(pct, text=label)

            screened = screen_resumes(st.session_state.job_data, st.session_state.candidates)
            st.session_state.screened = screened
            save_session_to_file()
            st.session_state.robi_mood = "completed"
            st.balloons()
            st.session_state.active_tab = "ranking"
            set_toast(f"Screening completed & saved! Ranked {len(screened)} candidates.")
            st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)


# ==================================================================
# VIEW 3: CANDIDATE RANKING & LEADERBOARD (1-to-1 Mirror)
# ==================================================================
elif active_tab == "ranking":
    if not st.session_state.screened:
        st.markdown("""
        <div class="robi-page-banner">
            <h2 class="robi-page-title">🏆 Candidate Rankings &amp; Leaderboard</h2>
            <p class="robi-page-desc">No screened candidates yet. Add resumes in the Screening tab to generate objective match rankings.</p>
        </div>
        """, unsafe_allow_html=True)
        render_robi_svg(mood="empty", message="No screened candidates yet! Go to Screening to analyze candidates.", size="md")
        if st.button("📂 Go to Resume Screening", type="primary"):
            st.session_state.active_tab = "screening"
            st.rerun()
        st.stop()

    # Header Banner + CSV Download
    b_left, b_right = st.columns([3.2, 1.3])
    with b_left:
        safe_job_title = html.escape(st.session_state.job_data.get("title", "Target Role"))
        st.markdown(f"""
        <div class="robi-page-banner" style="margin-bottom:0;">
            <h2 class="robi-page-title">🏆 Candidate Leaderboard — {safe_job_title}</h2>
            <p class="robi-page-desc">
                Ranked objectively using <strong>(70% × TF-IDF Cosine Similarity) + (30% × Required Skill Coverage)</strong>.
                Inspect any candidate to review full resume text or save hiring decisions.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with b_right:
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        csv_data = generate_csv_report(st.session_state.screened)
        st.download_button(
            label="📥 Download CSV Report",
            data=csv_data,
            file_name="ROBI_Candidate_Screening_Report.csv",
            mime="text/csv",
            use_container_width=True
        )
        if st.button("📂 Screen More Resumes", type="secondary", use_container_width=True, key="more_resumes_btn"):
            st.session_state.active_tab = "screening"
            st.rerun()

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # Search, Filter & Sort Toolbar
    f1, f2, f3 = st.columns([2.4, 1.3, 1.3])
    with f1:
        search_q = st.text_input("🔍 Search candidates by name, file, or skill", placeholder="e.g. Python, Alex, React...", key="cand_search")
    with f2:
        tier_filter = st.selectbox("Filter by Match Tier", ["All Candidates", "High Match (≥75%)", "Moderate (50–74%)", "Needs Review (<50%)"], key="tier_filter")
    with f3:
        sort_by = st.selectbox("Sort By", ["Overall Match Score", "TF-IDF Similarity", "Skill Coverage"], key="sort_by")

    filtered = []
    for c in st.session_state.screened:
        q = search_q.strip().lower()
        if q:
            haystack = " ".join([c.get("name", ""), c.get("filename", "")] + c.get("extracted_skills", [])).lower()
            if q not in haystack:
                continue
        sc = c.get("overall_score", 0)
        if tier_filter == "High Match (≥75%)" and sc < 75:
            continue
        if tier_filter == "Moderate (50–74%)" and not (50 <= sc < 75):
            continue
        if tier_filter == "Needs Review (<50%)" and sc >= 50:
            continue
        filtered.append(c)

    if sort_by == "TF-IDF Similarity":
        filtered.sort(key=lambda x: x.get("tfidf_score", 0), reverse=True)
    elif sort_by == "Skill Coverage":
        filtered.sort(key=lambda x: x.get("skill_coverage_score", 0), reverse=True)
    else:
        filtered.sort(key=lambda x: (x.get("overall_score", 0), x.get("tfidf_score", 0)), reverse=True)

    if not filtered:
        st.info("No candidates match your current search or filter.")
    else:
        for idx, cand in enumerate(filtered):
            rank = cand.get("rank", idx + 1)
            rank_cls = f"rank-{rank}" if rank in (1, 2, 3) else "rank-n"
            score = cand.get("overall_score", 0)
            tfidf = cand.get("tfidf_score", 0)
            cov = cand.get("skill_coverage_score", 0)

            if score >= 75:
                score_color, tier_lbl, tier_bg = "#059669", "Strong Match", "#ecfdf5"
            elif score >= 50:
                score_color, tier_lbl, tier_bg = "#d97706", "Moderate Match", "#fffbeb"
            else:
                score_color, tier_lbl, tier_bg = "#e11d48", "Needs Review", "#fff1f2"

            matched_html = "".join(f'<span class="chip chip-green">✓ {html.escape(s)}</span>' for s in cand.get("matched_skills", [])) or '<span style="font-size:0.78rem;color:#94a3b8;">None detected</span>'
            missing_html = "".join(f'<span class="chip chip-rose">! {html.escape(s)}</span>' for s in cand.get("missing_skills", [])) or '<span class="chip chip-green">100% Required Skills Covered</span>'
            addl_html = "".join(f'<span class="chip chip-purple">{html.escape(s)}</span>' for s in cand.get("additional_skills", [])[:8]) or '<span style="font-size:0.78rem;color:#94a3b8;">None</span>'

            status_map = {
                "shortlisted": ("Shortlisted", "chip-green"),
                "rejected": ("Rejected", "chip-rose"),
                "review": ("Under Review", "chip-indigo")
            }
            st_lbl, st_cls = status_map.get(cand.get("status", "review"), ("Under Review", "chip-indigo"))

            st.markdown(f"""
            <div class="robi-cand-card">
                <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px;margin-bottom:16px;">
                    <div style="display:flex;align-items:center;gap:14px;">
                        <div class="robi-rank-badge {rank_cls}">#{rank}</div>
                        <div>
                            <div style="font-size:1.12rem;font-weight:900;color:#0f172a;">
                                {html.escape(cand.get('name', 'Unknown'))}
                                <span class="chip {st_cls}" style="margin-left:8px;vertical-align:middle;">{st_lbl}</span>
                            </div>
                            <div style="font-size:0.78rem;color:#64748b;margin-top:2px;">
                                📄 {html.escape(cand.get('filename', ''))} · {len(cand.get('extracted_skills', []))} skills identified
                            </div>
                        </div>
                    </div>
                    <div style="text-align:right;background:{tier_bg};padding:8px 16px;border-radius:16px;border:1px solid {score_color}33;">
                        <div style="font-size:1.65rem;font-weight:900;color:{score_color};line-height:1.05;font-variant-numeric:tabular-nums;">{score}%</div>
                        <div style="font-size:0.7rem;font-weight:800;color:{score_color};text-transform:uppercase;letter-spacing:0.05em;">{tier_lbl}</div>
                    </div>
                </div>

                <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px;margin-bottom:16px;">
                    <div>
                        <div style="display:flex;justify-content:space-between;font-size:0.76rem;font-weight:700;color:#334155;">
                            <span>Overall Match</span><span style="font-variant-numeric:tabular-nums;">{score}%</span>
                        </div>
                        <div class="robi-bar-track"><div class="robi-bar-fill" style="width:{min(100, score)}%;background:linear-gradient(90deg,#7c3aed,#4f46e5);"></div></div>
                    </div>
                    <div>
                        <div style="display:flex;justify-content:space-between;font-size:0.76rem;font-weight:700;color:#334155;">
                            <span>TF-IDF Text Similarity (70%)</span><span style="font-variant-numeric:tabular-nums;">{tfidf}%</span>
                        </div>
                        <div class="robi-bar-track"><div class="robi-bar-fill" style="width:{min(100, tfidf)}%;background:#38bdf8;"></div></div>
                    </div>
                    <div>
                        <div style="display:flex;justify-content:space-between;font-size:0.76rem;font-weight:700;color:#334155;">
                            <span>Skill Coverage (30%)</span><span style="font-variant-numeric:tabular-nums;">{cov}%</span>
                        </div>
                        <div class="robi-bar-track"><div class="robi-bar-fill" style="width:{min(100, cov)}%;background:#10b981;"></div></div>
                    </div>
                </div>

                <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;border-top:1px solid #f1f5f9;padding-top:12px;">
                    <div>
                        <div style="font-size:0.72rem;font-weight:800;color:#047857;text-transform:uppercase;margin-bottom:4px;">Matched Required Skills</div>
                        {matched_html}
                    </div>
                    <div>
                        <div style="font-size:0.72rem;font-weight:800;color:#be123c;text-transform:uppercase;margin-bottom:4px;">Missing Skills (To Probe)</div>
                        {missing_html}
                    </div>
                    <div>
                        <div style="font-size:0.72rem;font-weight:800;color:#6b21a8;text-transform:uppercase;margin-bottom:4px;">Additional Bonus Skills</div>
                        {addl_html}
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Expandable Reviewer Notes, Status & Full Resume Drawer
            with st.expander(f"🔎 Inspect Full Resume & Save Recruiter Notes — {cand.get('name', 'Candidate')}"):
                d_left, d_right = st.columns([1.4, 1.0])
                with d_left:
                    st.markdown("**Extracted Resume Text**")
                    st.text_area(
                        "Resume Content",
                        value=cand.get("raw_text", ""),
                        height=210,
                        disabled=True,
                        key=f"raw_view_{idx}_{cand.get('filename', '')}",
                        label_visibility="collapsed"
                    )
                with d_right:
                    st.markdown("**Recruiter Decision & Notes**")
                    status_options = ["review", "shortlisted", "rejected"]
                    cur_status = cand.get("status", "review")
                    status_idx = status_options.index(cur_status) if cur_status in status_options else 0
                    new_status = st.selectbox(
                        "Candidate Status",
                        options=status_options,
                        index=status_idx,
                        format_func=lambda s: {"review": "Under Review", "shortlisted": "✅ Shortlisted", "rejected": "❌ Rejected"}[s],
                        key=f"status_sel_{idx}_{cand.get('filename', '')}"
                    )
                    new_notes = st.text_area(
                        "Interviewer Notes",
                        value=cand.get("reviewer_notes", ""),
                        placeholder="Add interview follow-up questions or hiring manager notes...",
                        height=115,
                        key=f"notes_txt_{idx}_{cand.get('filename', '')}"
                    )
                    if st.button("💾 Save Decision & Notes", type="primary", use_container_width=True, key=f"save_note_{idx}_{cand.get('filename', '')}"):
                        cand["status"] = new_status
                        cand["reviewer_notes"] = new_notes
                        # Sync back to candidates list too
                        for base_c in st.session_state.candidates:
                            if base_c.get("filename") == cand.get("filename"):
                                base_c["status"] = new_status
                                base_c["reviewer_notes"] = new_notes
                        save_session_to_file()
                        set_toast(f"Saved decision & notes for {cand.get('name', 'candidate')}!")
                        st.rerun()

    # Visual Score Comparison Chart Section
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    st.markdown('<div class="robi-white-card">', unsafe_allow_html=True)
    st.markdown("### 📊 Candidate Comparison Breakdown")
    chart_rendered = False
    if PANDAS_AVAILABLE and PLOTLY_AVAILABLE and pd and px:
        try:
            chart_df = pd.DataFrame([
                {
                    "Candidate": c["name"],
                    "Overall Score": c["overall_score"],
                    "TF-IDF Similarity": c["tfidf_score"],
                    "Skill Coverage": c["skill_coverage_score"]
                } for c in st.session_state.screened
            ])
            fig = px.bar(
                chart_df,
                x="Candidate",
                y=["Overall Score", "TF-IDF Similarity", "Skill Coverage"],
                barmode="group",
                color_discrete_sequence=["#7c3aed", "#38bdf8", "#10b981"]
            )
            fig.update_layout(
                paper_bgcolor="#ffffff",
                plot_bgcolor="#faf8ff",
                font=dict(family="Plus Jakarta Sans", color="#0f172a"),
                yaxis=dict(range=[0, 105], title="Score (%)"),
                xaxis=dict(title=""),
                legend_title_text="Metric",
                margin=dict(t=20, b=20, l=20, r=20)
            )
            st.plotly_chart(fig, use_container_width=True)
            chart_rendered = True
        except Exception:
            chart_rendered = False

    if not chart_rendered:
        for c in st.session_state.screened:
            st.markdown(f"""
            <div style="margin-bottom:12px;">
                <div style="display:flex;justify-content:space-between;font-size:0.84rem;font-weight:700;color:#0f172a;">
                    <span>Rank #{c['rank']} — {html.escape(c['name'])}</span>
                    <span style="color:#6d28d9;font-variant-numeric:tabular-nums;">Overall {c['overall_score']}% · TF-IDF {c['tfidf_score']}% · Skills {c['skill_coverage_score']}%</span>
                </div>
                <div class="robi-bar-track" style="height:12px;">
                    <div class="robi-bar-fill" style="width:{min(100, c['overall_score'])}%;background:linear-gradient(90deg,#7c3aed,#4f46e5);"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


# ==================================================================
# VIEW 4: ABOUT PROJECT (Academic Architecture & Math)
# ==================================================================
elif active_tab == "about":
    st.markdown("""
    <div class="robi-page-banner">
        <h2 class="robi-page-title">ℹ️ About ROBI — System Architecture &amp; NLP Pipeline</h2>
        <p class="robi-page-desc">
            Transparent, deterministic, offline AI resume screening designed for academic project evaluation and ethical hiring workflows.
        </p>
    </div>
    """, unsafe_allow_html=True)

    a1, a2 = st.columns(2, gap="large")
    with a1:
        st.markdown("""
        <div class="robi-white-card">
            <h3 style="margin-top:0;color:#0f172a;">1. Problem Statement &amp; Solution</h3>
            <p style="font-size:0.9rem;color:#475569;line-height:1.65;">
                Recruiters routinely screen hundreds of resumes per opening. Manual review is slow,
                inconsistent, and susceptible to fatigue or unconscious bias. <strong>ROBI</strong> automates
                the first-pass relevance screening completely offline using classical Natural Language Processing
                (TF-IDF + Cosine Similarity) combined with a curated 70+ technical &amp; soft skill taxonomy.
            </p>
            <h4 style="color:#6d28d9;margin-top:18px;">5-Stage NLP Pipeline</h4>
            <ol style="font-size:0.88rem;color:#334155;line-height:1.7;padding-left:18px;">
                <li><strong>Ingestion</strong> — PDF (<code>pypdf</code>), DOCX (<code>python-docx</code>), TXT, or manual paste.</li>
                <li><strong>Preprocessing</strong> — Case normalization, symbol cleanup, stopword filtering.</li>
                <li><strong>Skill Extraction</strong> — Boundary-aware regex matching across 7 skill categories.</li>
                <li><strong>Vectorization</strong> — Unigram/bigram TF-IDF matrix &amp; Cosine Similarity.</li>
                <li><strong>Explainable Ranking</strong> — Weighted score + matched/missing gap report + CSV export.</li>
            </ol>
        </div>
        """, unsafe_allow_html=True)

    with a2:
        st.markdown('<div class="robi-white-card">', unsafe_allow_html=True)
        st.markdown("### 2. Transparent Mathematical Scoring")
        st.latex(r"\text{Overall Score} = (0.70 \times \text{TF-IDF Similarity}) + (0.30 \times \text{Skill Coverage})")
        st.latex(r"\text{Cosine Similarity}(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2}")
        st.latex(r"\text{Skill Coverage} = \left(\frac{\text{Matched Required Skills}}{\text{Total Required Skills}}\right) \times 100")
        st.markdown("""
        <p style="font-size:0.86rem;color:#475569;margin-top:12px;">
            <strong>Ethical Guardrail:</strong> ROBI never parses photos, age, gender, or nationality,
            and saves all data strictly on your local machine (<code>saved_data/session.json</code>) with zero paid APIs.
        </p>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Show 70+ Skill Dictionary Overview
    st.markdown('<div class="robi-white-card">', unsafe_allow_html=True)
    st.markdown("### 3. Built-in Categorized Skill Dictionary")
    cat_cols = st.columns(2)
    for idx, (cat_name, skills_list) in enumerate(SKILL_DATABASE.items()):
        with cat_cols[idx % 2]:
            chips = "".join(f'<span class="chip chip-purple">{html.escape(s)}</span>' for s in skills_list)
            st.markdown(f"<div style='margin-bottom:12px;'><div style='font-weight:800;font-size:0.84rem;color:#0f172a;margin-bottom:4px;'>{html.escape(cat_name)} ({len(skills_list)})</div>{chips}</div>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


# ==================================================================
# VIEW 5: VIVA PREPARATION GUIDE
# ==================================================================
elif active_tab == "viva":
    st.markdown("""
    <div class="robi-page-banner">
        <h2 class="robi-page-title">🎓 Viva Examination &amp; Project Defense Guide</h2>
        <p class="robi-page-desc">
            Ready-to-use academic talking points and model answers for defending ROBI in front of your college panel.
        </p>
    </div>
    """, unsafe_allow_html=True)

    viva_qa = [
        ("Q1: Why use TF-IDF instead of simple keyword counting?",
         "Simple word counts unfairly reward generic words like 'experience', 'work', or 'team'. TF-IDF (Term Frequency–Inverse Document Frequency) down-weights terms common across every document and amplifies high-signal domain terms like 'FastAPI', 'PyTorch', or 'Docker'."),
        ("Q2: Why do we use Cosine Similarity instead of Euclidean Distance?",
         "Cosine Similarity measures the angle between two TF-IDF document vectors rather than their magnitude. That means a concise 1-page resume and a detailed 3-page resume with the same relevant vocabulary are compared fairly without length bias."),
        ("Q3: Why combine 70% TF-IDF with 30% Required Skill Coverage?",
         "TF-IDF captures rich contextual narrative alignment across projects and job responsibilities, while explicit Skill Coverage guarantees that candidates who meet exact non-negotiable technical requirements are transparently rewarded and skill gaps are surfaced."),
        ("Q4: How does ROBI ensure fairness, privacy, and zero API cost?",
         "All parsing, vectorization, and session persistence run 100% locally in Python with no external cloud API keys. ROBI strips demographic cues and operates strictly as an explainable human decision-support tool."),
        ("Q5: How does ROBI stay resilient on restricted Windows college/enterprise laptops?",
         "ROBI uses Scikit-learn, Pandas, and Plotly when available, and includes built-in pure-Python fallbacks for TF-IDF vectorization, Cosine Similarity, CSV generation, and visual bar charts so Windows Application Control DLL policies never crash the demo.")
    ]
    for q, a in viva_qa:
        with st.expander(q, expanded=True):
            st.markdown(f"<p style='font-size:0.9rem;color:#334155;line-height:1.65;margin:0;'>{html.escape(a)}</p>", unsafe_allow_html=True)
