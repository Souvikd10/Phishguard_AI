"""Reusable dark-glassmorphism UI components, SVG icons, and styling for PhishGuard AI."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

import streamlit as st

from config import APP_NAME, APP_VERSION, INTERNSHIP_LABEL, LOGO_PATH


# Minimal Lucide-style SVG icons
ICONS: dict[str, str] = {
    "dashboard": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/>'
        '<rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/></svg>'
    ),
    "scanner": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
        '<path d="m9 12 2 2 4-4"/></svg>'
    ),
    "analytics": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>'
    ),
    "about": (
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>'
    ),
    "database": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#00D4FF" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/>'
        '<path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/></svg>'
    ),
    "target": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#8B5CF6" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>'
    ),
    "check_circle": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#32D6A0" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg>'
    ),
    "radar": (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#00D4FF" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M19.07 4.93A10 10 0 0 0 6.99 3.34"/><path d="M4 6h.01"/>'
        '<path d="M2.29 9.62A10 10 0 1 0 21.31 8.35"/><path d="M16.24 7.76A6 6 0 1 0 8.23 16.67"/>'
        '<path d="M12 18h.01"/><path d="M17.99 11.66A6 6 0 0 1 15.77 16.67"/>'
        '<circle cx="12" cy="12" r="2"/></svg>'
    ),
    "shield_alert": (
        '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#FF5577" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
        '<path d="M12 8v4"/><path d="M12 16h.01"/></svg>'
    ),
    "shield_check": (
        '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#32D6A0" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
        '<path d="m9 12 2 2 4-4"/></svg>'
    ),
}


def load_logo_svg(path: Path = LOGO_PATH) -> str:
    """Read SVG logo from assets, falling back to inline vector shield."""
    try:
        if path.exists():
            return path.read_text(encoding="utf-8")
    except OSError:
        pass
    return ICONS["scanner"]


def inject_custom_css() -> None:
    """Inject the Dark Glassmorphism + Neon Cybersecurity stylesheet into Streamlit."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

        :root {
            --bg-main: #070B18;
            --bg-secondary: #0D1426;
            --glass-bg: rgba(255, 255, 255, 0.045);
            --glass-bg-hover: rgba(255, 255, 255, 0.075);
            --glass-border: rgba(255, 255, 255, 0.12);
            --purple: #8B5CF6;
            --cyan: #00D4FF;
            --green: #32D6A0;
            --red: #FF5577;
            --text-main: #F4F6FF;
            --text-muted: #929DB7;
        }

        html, body, [class*="css"], .stApp {
            font-family: 'Inter', 'Manrope', -apple-system, BlinkMacSystemFont, sans-serif;
            color: var(--text-main);
        }

        .stApp {
            background-color: var(--bg-main);
            background-image:
                radial-gradient(circle at 12% 14%, rgba(139, 92, 246, 0.18) 0%, transparent 42%),
                radial-gradient(circle at 86% 18%, rgba(0, 212, 255, 0.14) 0%, transparent 38%),
                radial-gradient(circle at 52% 88%, rgba(139, 92, 246, 0.10) 0%, transparent 48%),
                linear-gradient(160deg, #070B18 0%, #0A1022 50%, #0D1426 100%);
            background-size: 130% 130%;
            animation: ambientDrift 22s ease-in-out infinite alternate;
            overflow-x: hidden;
        }

        @keyframes ambientDrift {
            0% { background-position: 0% 0%; }
            100% { background-position: 100% 60%; }
        }

        @keyframes fadeUp {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        @keyframes pulseRing {
            0%, 100% { box-shadow: 0 0 0 0 rgba(0, 212, 255, 0.35); }
            50% { box-shadow: 0 0 0 6px rgba(0, 212, 255, 0.0); }
        }

        @keyframes scanBeam {
            0% { transform: translateX(-100%); }
            100% { transform: translateX(300%); }
        }

        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation: none !important;
                transition: none !important;
            }
        }

        /* Keep header transparent for mobile sidebar toggle, hide Chrome/menu clutter */
        [data-testid="stHeader"] {
            background: transparent !important;
        }
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        #MainMenu,
        footer {
            display: none !important;
        }

        /* Main container sizing */
        .block-container {
            padding-top: 1.4rem !important;
            padding-bottom: 3rem !important;
            max-width: 1260px !important;
            animation: fadeUp 0.35s ease-out;
        }

        /* Sidebar glass surface */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(13, 20, 38, 0.92) 0%, rgba(7, 11, 24, 0.96) 100%) !important;
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border-right: 1px solid rgba(255, 255, 255, 0.10);
        }

        section[data-testid="stSidebar"] .block-container {
            padding-top: 1.2rem !important;
        }

        /* Sidebar Navigation Buttons */
        section[data-testid="stSidebar"] .stButton > button {
            width: 100%;
            justify-content: flex-start !important;
            text-align: left !important;
            padding: 0.72rem 1rem !important;
            border-radius: 14px !important;
            font-weight: 600 !important;
            font-size: 0.93rem !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            background: rgba(255, 255, 255, 0.03) !important;
            color: #C7D0E8 !important;
            transition: all 0.2s ease !important;
        }

        section[data-testid="stSidebar"] .stButton > button:hover {
            background: rgba(139, 92, 246, 0.14) !important;
            border-color: rgba(0, 212, 255, 0.35) !important;
            color: #F4F6FF !important;
            transform: translateX(2px);
        }

        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, rgba(139, 92, 246, 0.34), rgba(0, 212, 255, 0.24)) !important;
            border: 1px solid rgba(0, 212, 255, 0.48) !important;
            color: #FFFFFF !important;
            box-shadow: 0 8px 24px rgba(139, 92, 246, 0.22);
        }

        /* Main-area buttons */
        .stMainBlockContainer .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #8B5CF6 0%, #3B82F6 52%, #00D4FF 100%) !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(255, 255, 255, 0.22) !important;
            border-radius: 14px !important;
            padding: 0.65rem 1.35rem !important;
            font-weight: 600 !important;
            box-shadow: 0 10px 26px rgba(139, 92, 246, 0.28);
            transition: transform 0.2s ease, box-shadow 0.2s ease !important;
        }

        .stMainBlockContainer .stButton > button[kind="primary"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 14px 32px rgba(0, 212, 255, 0.32);
        }

        .stMainBlockContainer .stButton > button[kind="secondary"] {
            background: rgba(255, 255, 255, 0.045) !important;
            color: #F4F6FF !important;
            border: 1px solid rgba(255, 255, 255, 0.14) !important;
            border-radius: 14px !important;
            padding: 0.62rem 1rem !important;
            font-weight: 500 !important;
            min-height: 2.9rem;
            backdrop-filter: blur(12px);
            transition: all 0.2s ease !important;
        }

        /* Style Streamlit bordered containers as native Glassmorphism cards */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(255, 255, 255, 0.045) !important;
            backdrop-filter: blur(18px) !important;
            -webkit-backdrop-filter: blur(18px) !important;
            border: 1px solid rgba(255, 255, 255, 0.12) !important;
            border-radius: 22px !important;
            padding: 1.25rem 1.4rem !important;
            box-shadow:
                0 18px 42px rgba(3, 6, 18, 0.45),
                inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
        }

        [data-testid="stVerticalBlockBorderWrapper"] > div {
            gap: 0.65rem !important;
        }

        /* Do NOT apply glass card styling to layout column wrappers */
        [data-testid="stColumn"] > [data-testid="stVerticalBlockBorderWrapper"] {
            background: transparent !important;
            backdrop-filter: none !important;
            -webkit-backdrop-filter: none !important;
            border: none !important;
            border-radius: 0 !important;
            padding: 0 !important;
            box-shadow: none !important;
        }

        .stMainBlockContainer .stButton > button[kind="secondary"]:hover {
            background: rgba(255, 255, 255, 0.09) !important;
            border-color: rgba(139, 92, 246, 0.48) !important;
            transform: translateY(-1px);
        }

        .stButton > button:focus-visible {
            outline: 2px solid #00D4FF !important;
            outline-offset: 2px !important;
        }

        /* Text area glass styling */
        .stTextArea textarea {
            background: rgba(7, 11, 24, 0.72) !important;
            color: #F4F6FF !important;
            border: 1px solid rgba(255, 255, 255, 0.14) !important;
            border-radius: 18px !important;
            padding: 1rem 1.1rem !important;
            font-size: 0.96rem !important;
            line-height: 1.6 !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
        }

        .stTextArea textarea:focus {
            border-color: #00D4FF !important;
            box-shadow: 0 0 0 3px rgba(0, 212, 255, 0.16) !important;
        }

        /* Glass card building blocks */
        .pg-glass {
            background: var(--glass-bg);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border: 1px solid var(--glass-border);
            border-radius: 22px;
            padding: 1.45rem 1.6rem;
            box-shadow:
                0 18px 42px rgba(3, 6, 18, 0.48),
                inset 0 1px 0 rgba(255, 255, 255, 0.08);
            transition: transform 0.24s ease, border-color 0.24s ease, background 0.24s ease;
        }

        .pg-glass-hover:hover {
            transform: translateY(-3px);
            background: var(--glass-bg-hover);
            border-color: rgba(0, 212, 255, 0.34);
        }

        /* Top navigation header */
        .pg-topbar {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            padding: 1.05rem 1.4rem;
            margin-bottom: 1.4rem;
            background: rgba(13, 20, 38, 0.65);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border: 1px solid rgba(255, 255, 255, 0.10);
            border-radius: 20px;
            box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.07);
        }

        .pg-topbar-title {
            font-family: 'Manrope', 'Inter', sans-serif;
            font-size: 1.32rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #F4F6FF;
            margin: 0;
        }

        .pg-topbar-desc {
            font-size: 0.87rem;
            color: #929DB7;
            margin: 0.15rem 0 0 0;
        }

        .pg-pill-row {
            display: flex;
            align-items: center;
            gap: 0.6rem;
            flex-wrap: wrap;
        }

        .pg-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.38rem 0.82rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            border: 1px solid rgba(255, 255, 255, 0.14);
            background: rgba(255, 255, 255, 0.05);
            color: #F4F6FF;
        }

        .pg-dot-ok {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #32D6A0;
            animation: pulseRing 2.4s infinite;
        }

        .pg-dot-warn {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #FF5577;
        }

        /* Hero card */
        .pg-hero {
            position: relative;
            overflow: hidden;
            padding: 2.3rem 2.2rem;
            border-radius: 24px;
            background:
                radial-gradient(circle at 85% 22%, rgba(0, 212, 255, 0.18), transparent 45%),
                radial-gradient(circle at 18% 82%, rgba(139, 92, 246, 0.22), transparent 52%),
                rgba(255, 255, 255, 0.045);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border: 1px solid rgba(255, 255, 255, 0.14);
            box-shadow: 0 24px 55px rgba(2, 5, 16, 0.58), inset 0 1px 0 rgba(255, 255, 255, 0.10);
            margin-bottom: 1.5rem;
        }

        .pg-eyebrow {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.32rem 0.78rem;
            border-radius: 999px;
            background: rgba(139, 92, 246, 0.16);
            border: 1px solid rgba(139, 92, 246, 0.4);
            color: #C4B5FD;
            font-size: 0.76rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            margin-bottom: 0.9rem;
        }

        .pg-hero-title {
            font-family: 'Manrope', 'Inter', sans-serif;
            font-size: clamp(1.9rem, 3.6vw, 2.85rem);
            font-weight: 800;
            line-height: 1.12;
            letter-spacing: -0.03em;
            margin: 0 0 0.7rem 0;
            color: #F4F6FF;
        }

        .pg-gradient-text {
            background: linear-gradient(120deg, #F4F6FF 10%, #A78BFA 52%, #00D4FF 95%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .pg-hero-sub {
            font-size: 1.12rem;
            font-weight: 500;
            color: #DCE3F8;
            margin: 0 0 0.45rem 0;
        }

        .pg-hero-body {
            font-size: 0.96rem;
            color: #929DB7;
            max-width: 640px;
            margin: 0;
            line-height: 1.6;
        }

        /* Metric cards */
        .pg-stat-card {
            background: rgba(255, 255, 255, 0.045);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 20px;
            padding: 1.25rem 1.3rem;
            box-shadow: 0 14px 36px rgba(3, 6, 18, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.08);
            transition: transform 0.22s ease, border-color 0.22s ease;
            height: 100%;
        }

        .pg-stat-card:hover {
            transform: translateY(-3px);
            border-color: rgba(0, 212, 255, 0.36);
        }

        .pg-stat-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.65rem;
        }

        .pg-stat-label {
            font-size: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #929DB7;
        }

        .pg-stat-icon {
            width: 36px;
            height: 36px;
            border-radius: 11px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.10);
        }

        .pg-stat-value {
            font-family: 'Manrope', 'Inter', sans-serif;
            font-size: 1.95rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: #F4F6FF;
            line-height: 1.15;
        }

        .pg-stat-foot {
            margin-top: 0.45rem;
            font-size: 0.8rem;
            color: #929DB7;
        }

        /* Result banners */
        .pg-result-danger {
            background: linear-gradient(145deg, rgba(255, 85, 119, 0.14), rgba(13, 20, 38, 0.82));
            border: 1px solid rgba(255, 85, 119, 0.45);
            border-radius: 22px;
            padding: 1.5rem 1.65rem;
            box-shadow: 0 18px 42px rgba(255, 85, 119, 0.12);
        }

        .pg-result-safe {
            background: linear-gradient(145deg, rgba(50, 214, 160, 0.13), rgba(13, 20, 38, 0.82));
            border: 1px solid rgba(50, 214, 160, 0.42);
            border-radius: 22px;
            padding: 1.5rem 1.65rem;
            box-shadow: 0 18px 42px rgba(50, 214, 160, 0.10);
        }

        .pg-prob-track {
            width: 100%;
            height: 10px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.08);
            overflow: hidden;
            margin: 0.7rem 0;
        }

        .pg-prob-fill-danger {
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #F43F5E, #FF5577);
        }

        .pg-prob-fill-safe {
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #10B981, #32D6A0);
        }

        /* Highlighted message box */
        .pg-highlight-box {
            background: rgba(7, 11, 24, 0.78);
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            font-size: 0.93rem;
            line-height: 1.7;
            color: #DCE3F8;
            word-break: break-word;
        }

        .pg-mark {
            padding: 0.1rem 0.34rem;
            border-radius: 6px;
            font-weight: 600;
        }

        .pg-mark-high {
            background: rgba(255, 85, 119, 0.25);
            border: 1px solid rgba(255, 85, 119, 0.55);
            color: #FFD1DC;
        }

        .pg-mark-medium {
            background: rgba(245, 158, 11, 0.22);
            border: 1px solid rgba(245, 158, 11, 0.5);
            color: #FDE68A;
        }

        .pg-chip {
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            padding: 0.28rem 0.68rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            margin: 0.2rem 0.28rem 0.2rem 0;
            background: rgba(139, 92, 246, 0.16);
            border: 1px solid rgba(139, 92, 246, 0.42);
            color: #E9D5FF;
        }

        .pg-scan-bar {
            width: 100%;
            height: 4px;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.08);
            overflow: hidden;
            margin: 0.6rem 0;
        }

        .pg-scan-beam {
            width: 35%;
            height: 100%;
            background: linear-gradient(90deg, transparent, #00D4FF, #8B5CF6, transparent);
            animation: scanBeam 1.2s ease-in-out infinite;
        }

        .pg-section-title {
            font-family: 'Manrope', 'Inter', sans-serif;
            font-size: 1.08rem;
            font-weight: 700;
            color: #F4F6FF;
            margin: 0 0 0.35rem 0;
        }

        .pg-muted {
            color: #929DB7;
            font-size: 0.88rem;
        }

        /* Responsive adjustments */
        @media (max-width: 768px) {
            .block-container {
                padding-top: 2.85rem !important;
            }
            .pg-hero {
                padding: 1.5rem 1.25rem;
            }
            .pg-topbar {
                padding: 0.9rem 1rem;
            }
            .pg-stat-value {
                font-size: 1.55rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand() -> None:
    """Render PhishGuard AI logo and title inside the sidebar."""
    logo_svg = load_logo_svg()
    st.sidebar.markdown(
        f"""
        <div style="display:flex;align-items:center;gap:0.82rem;padding:0.25rem 0.25rem 1rem 0.25rem;
                    border-bottom:1px solid rgba(255,255,255,0.09);margin-bottom:1rem;">
            <div style="width:44px;height:44px;flex-shrink:0;">{logo_svg}</div>
            <div>
                <div style="font-family:'Manrope',sans-serif;font-weight:800;font-size:1.14rem;
                            letter-spacing:-0.02em;color:#F4F6FF;">{html.escape(APP_NAME)}</div>
                <div style="font-size:0.74rem;color:#929DB7;font-weight:500;">Threat Intelligence</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_footer(model_ready: bool, selected_model_name: str | None) -> None:
    """Render model status indicator, version, and internship label at sidebar bottom."""
    dot_class = "pg-dot-ok" if model_ready else "pg-dot-warn"
    status_label = "AI Engine Online" if model_ready else "Model Not Trained"
    model_sub = html.escape(selected_model_name) if selected_model_name else "Run train_model.py"

    st.sidebar.markdown(
        f"""
        <div style="margin-top:2rem;padding:1rem;border-radius:18px;
                    background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.10);">
            <div style="display:flex;align-items:center;gap:0.55rem;margin-bottom:0.35rem;">
                <span class="{dot_class}"></span>
                <span style="font-size:0.83rem;font-weight:600;color:#F4F6FF;">{status_label}</span>
            </div>
            <div style="font-size:0.76rem;color:#929DB7;margin-bottom:0.75rem;">
                Pipeline: {model_sub}
            </div>
            <div style="border-top:1px solid rgba(255,255,255,0.08);padding-top:0.65rem;
                        display:flex;flex-direction:column;gap:0.2rem;">
                <span style="font-size:0.74rem;color:#A78BFA;font-weight:600;">{html.escape(INTERNSHIP_LABEL)}</span>
                <span style="font-size:0.72rem;color:#929DB7;">Version {html.escape(APP_VERSION)}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_top_bar(title: str, description: str, model_ready: bool, scan_count: int) -> None:
    """Render the top contextual bar across all pages."""
    dot_class = "pg-dot-ok" if model_ready else "pg-dot-warn"
    model_text = "ML Model Ready" if model_ready else "Model Unavailable"

    st.markdown(
        f"""
        <div class="pg-topbar">
            <div>
                <h1 class="pg-topbar-title">{html.escape(title)}</h1>
                <p class="pg-topbar-desc">{html.escape(description)}</p>
            </div>
            <div class="pg-pill-row">
                <span class="pg-pill">
                    <span class="{dot_class}"></span>
                    {model_text}
                </span>
                <span class="pg-pill" style="color:#C4B5FD;">
                    Session Scans: {int(scan_count)}
                </span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_card(label: str, value: str, footnote: str, icon_key: str) -> None:
    """Render a glassmorphism metric card."""
    icon_svg = ICONS.get(icon_key, ICONS["target"])
    st.markdown(
        f"""
        <div class="pg-stat-card">
            <div class="pg-stat-head">
                <span class="pg-stat-label">{html.escape(label)}</span>
                <span class="pg-stat-icon">{icon_svg}</span>
            </div>
            <div class="pg-stat-value">{html.escape(value)}</div>
            <div class="pg-stat-foot">{html.escape(footnote)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_prediction_result(result: dict[str, Any]) -> None:
    """Render the ML prediction card with exact probability and safe recommendations."""
    is_suspicious = bool(result["is_suspicious"])
    phishing_pct = result["phishing_probability"] * 100.0
    legit_pct = result["legitimate_probability"] * 100.0

    if is_suspicious:
        card_class = "pg-result-danger"
        icon_svg = ICONS["shield_alert"]
        heading = "Potentially Suspicious Message"
        accent = "#FF5577"
        fill_class = "pg-prob-fill-danger"
        primary_prob = phishing_pct
        prob_caption = f"Predicted Suspicious / Phishing Probability: {phishing_pct:.1f}%"
        recommendation = (
            "Do not click unverified links, download unexpected attachments, or share passwords, "
            "OTPs, or financial information. Verify any request directly through an official website or phone number."
        )
    else:
        card_class = "pg-result-safe"
        icon_svg = ICONS["shield_check"]
        heading = "No Known Suspicious Pattern Detected"
        accent = "#32D6A0"
        fill_class = "pg-prob-fill-safe"
        primary_prob = legit_pct
        prob_caption = f"Predicted Legitimate Probability: {legit_pct:.1f}% (Suspicious class: {phishing_pct:.1f}%)"
        recommendation = (
            "A legitimate classification is a statistical estimate based on message text, not proof of safety. "
            "Always verify sender identity, domain spelling, and unexpected requests independently."
        )

    st.markdown(
        f"""
        <div class="{card_class}">
            <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:1rem;flex-wrap:wrap;">
                <div style="display:flex;align-items:center;gap:0.85rem;">
                    <div style="width:48px;height:48px;border-radius:14px;display:flex;align-items:center;
                                justify-content:center;background:rgba(255,255,255,0.06);
                                border:1px solid rgba(255,255,255,0.14);">{icon_svg}</div>
                    <div>
                        <div style="font-size:0.78rem;text-transform:uppercase;letter-spacing:0.06em;
                                    font-weight:700;color:{accent};">
                            ML Classification Output
                        </div>
                        <h2 style="font-family:'Manrope',sans-serif;font-size:1.38rem;font-weight:800;
                                   margin:0.1rem 0 0 0;color:#F4F6FF;">{heading}</h2>
                    </div>
                </div>
                <div style="text-align:right;">
                    <div style="font-family:'Manrope',sans-serif;font-size:1.85rem;font-weight:800;color:{accent};">
                        {primary_prob:.1f}%
                    </div>
                    <div style="font-size:0.76rem;color:#929DB7;">Model Probability</div>
                </div>
            </div>
            <div class="pg-prob-track">
                <div class="{fill_class}" style="width:{min(max(primary_prob, 2.0), 100.0):.1f}%;"></div>
            </div>
            <div style="font-size:0.84rem;color:#DCE3F8;font-weight:600;margin-bottom:0.65rem;">
                {html.escape(prob_caption)}
            </div>
            <p style="font-size:0.9rem;color:#DCE3F8;line-height:1.58;margin:0 0 0.75rem 0;">
                {html.escape(result["explanation_summary"])}
            </p>
            <div style="padding:0.85rem 1rem;border-radius:14px;background:rgba(7,11,24,0.55);
                        border:1px solid rgba(255,255,255,0.10);font-size:0.85rem;color:#C7D0E8;line-height:1.55;">
                <strong style="color:#F4F6FF;">Safety Guidance:</strong> {html.escape(recommendation)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
