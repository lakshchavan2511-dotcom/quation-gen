from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parent

def apply_glass_theme():
    css_path = ROOT / "assets" / "glass.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

def render_hero():
    html_path = ROOT / "templates" / "hero.html"
    if html_path.exists():
        st.markdown(html_path.read_text(encoding="utf-8"), unsafe_allow_html=True)
