"""
3PigeonAI Premium Streamlit Frontend - 3D Motion-Driven Interface (Obsidian & Amber Theme)
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))

import streamlit as st

from frontend.components.upload_card import UploadCard
from frontend.components.chat_box import ChatBox
from frontend.components.insights_panel import InsightsPanel
from frontend.components.quick_questions import PRIMARY_QUESTIONS
from frontend.components.recruiter_views import RecruiterViews
from frontend.components import scroll_pigeon, tilt_gestures
from frontend.components.pigeon_svg import render_pigeon_emoji_inline, render_pigeon_emoji_raw
from frontend.services.api_client import APIClient
from frontend.utils.session_manager import SessionManager


st.set_page_config(
    page_title="3PigeonAI",
    page_icon="🕊️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------
# 3D Motion-Driven Visual System - Obsidian & Amber Theme
# -----------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

:root {
    /* Obsidian & Amber Theme - single warm accent, near-black surfaces */
    --accent: #FF8C00;
    --accent-light: #FFB340;
    --accent-glow: rgba(255, 140, 0, 0.5);
    --accent-deep: #CC7000;
    --accent-deep-glow: rgba(204, 112, 0, 0.5);
    --bg-deep: #050505;
    --bg-mid: #161412;
    --card-bg: rgba(26, 22, 18, 0.72);
    --line: rgba(255, 179, 64, 0.22);
    --line-strong: rgba(255, 179, 64, 0.35);
    --text: #F5F5F7;
    --muted: #86868B;
    --muted-strong: #C7C7CC;
    --success: #22C55E;
    --error: #EF4444;
    --warning: #F59E0B;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Background - drifting aurora, not just a static pulse */
.stApp {
    background: var(--bg-deep);
    color: var(--text);
}

.stApp::before {
    content: '';
    position: fixed;
    top: -20%; left: -20%; right: -20%; bottom: -20%;
    pointer-events: none;
    z-index: 0;
    background:
        radial-gradient(ellipse 800px 600px at 15% 15%, rgba(255, 140, 0, 0.3) 0%, transparent 55%),
        radial-gradient(ellipse 700px 700px at 85% 20%, rgba(204, 112, 0, 0.22) 0%, transparent 55%),
        radial-gradient(ellipse 900px 700px at 75% 90%, rgba(255, 179, 64, 0.18) 0%, transparent 55%),
        radial-gradient(ellipse 600px 600px at 10% 85%, rgba(204, 112, 0, 0.16) 0%, transparent 55%);
    animation: auroraDrift 18s ease-in-out infinite alternate;
    filter: blur(2px);
}

@keyframes auroraDrift {
    0%   { transform: translate(0, 0) scale(1) rotate(0deg); opacity: 0.85; }
    50%  { transform: translate(3%, -2%) scale(1.08) rotate(3deg); opacity: 1; }
    100% { transform: translate(-2%, 3%) scale(1.03) rotate(-2deg); opacity: 0.9; }
}

/* Subtle grid pattern */
.stApp::after {
    content: '';
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    pointer-events: none;
    z-index: 0;
    background-image: 
        radial-gradient(circle at 10% 20%, rgba(255, 140, 0, 0.03) 1px, transparent 1px),
        radial-gradient(circle at 90% 80%, rgba(204, 112, 0, 0.02) 1px, transparent 1px);
    background-size: 60px 60px, 80px 80px;
    animation: gridDrift 20s linear infinite;
}

@keyframes gridDrift {
    0% { transform: translate(0, 0); }
    100% { transform: translate(60px, 80px); }
}

/* Main content above background */
.block-container {
    max-width: 1400px;
    padding-top: 1rem;
    padding-bottom: 2rem;
    position: relative;
    z-index: 10;
}

[data-testid="stHeader"] { background: transparent; }

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(18, 16, 14, 0.97), rgba(3, 9, 25, 0.98));
    border-right: 1px solid var(--line);
}

[data-testid="stSidebar"] * { color: #E2E8F0; }

/* Bordered content cards - applied to Streamlit's native st.container(border=True),
   which actually wraps its children (unlike a hand-written <div> spanning
   multiple st.markdown calls, which the browser auto-closes empty). */
@property --border-angle {
    syntax: '<angle>';
    inherits: false;
    initial-value: 0deg;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    position: relative;
    background: linear-gradient(145deg, var(--card-bg), rgba(18, 16, 14, 0.67));
    border: 1px solid var(--line) !important;
    border-radius: 24px !important;
    /* Layered elevation: a tight contact shadow, a mid lift, and a soft
       ambient glow underneath - reads as real depth, not a flat drop-shadow. */
    box-shadow:
        0 1px 2px rgba(0, 0, 0, 0.3),
        0 8px 24px rgba(0, 0, 0, 0.25),
        0 24px 60px rgba(255, 140, 0, 0.1);
    backdrop-filter: blur(18px);
    transition: border-color 0.3s ease, box-shadow 0.35s ease, transform 0.1s ease-out;
    isolation: isolate;
}
/* Glass sheen: a thin diagonal light catch across the top edge */
[data-testid="stVerticalBlockBorderWrapper"]::after {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: 24px;
    background: linear-gradient(115deg, rgba(255,255,255,0.06) 0%, transparent 18%);
    pointer-events: none;
    z-index: 1;
}
/* Animated rotating gradient border, revealed on hover - the signature
   "premium AI product" glow, built with a masked conic-gradient ring. */
[data-testid="stVerticalBlockBorderWrapper"]::before {
    content: '';
    position: absolute;
    inset: -1px;
    border-radius: 25px;
    padding: 1px;
    background: conic-gradient(from var(--border-angle), var(--accent), var(--accent-deep), var(--accent-light), var(--accent));
    -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    opacity: 0;
    transition: opacity 0.35s ease;
    animation: rotateBorder 4s linear infinite;
    pointer-events: none;
}
@keyframes rotateBorder {
    to { --border-angle: 360deg; }
}
[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: var(--line-strong) !important;
    box-shadow:
        0 1px 2px rgba(0, 0, 0, 0.3),
        0 12px 32px rgba(0, 0, 0, 0.3),
        0 30px 70px rgba(255, 140, 0, 0.25);
}
[data-testid="stVerticalBlockBorderWrapper"]:hover::before {
    opacity: 1;
}

/* Ambient floating orbs - real elements (not pseudo), each on its own
   drift path/timing for convincing parallax depth behind the content. */
.ambient-orb {
    position: fixed;
    border-radius: 50%;
    pointer-events: none;
    z-index: 0;
    filter: blur(1px);
}
.orb-1 {
    width: 280px; height: 280px; top: 8%; left: 6%;
    background: radial-gradient(circle, rgba(255, 140, 0, 0.22) 0%, transparent 70%);
    animation: orbDrift1 14s ease-in-out infinite;
}
.orb-2 {
    width: 220px; height: 220px; top: 55%; right: 8%;
    background: radial-gradient(circle, rgba(204, 112, 0, 0.20) 0%, transparent 70%);
    animation: orbDrift2 16s ease-in-out infinite;
}
.orb-3 {
    width: 180px; height: 180px; bottom: 10%; left: 30%;
    background: radial-gradient(circle, rgba(255, 179, 64, 0.16) 0%, transparent 70%);
    animation: orbDrift3 20s ease-in-out infinite;
}
@keyframes orbDrift1 {
    0%, 100% { transform: translate(0, 0) scale(1); }
    50% { transform: translate(40px, 30px) scale(1.15); }
}
@keyframes orbDrift2 {
    0%, 100% { transform: translate(0, 0) scale(1); }
    50% { transform: translate(-30px, -40px) scale(1.1); }
}
@keyframes orbDrift3 {
    0%, 100% { transform: translate(0, 0) scale(1); }
    50% { transform: translate(20px, -25px) scale(1.2); }
}

/* Entrance Animations */
@keyframes entranceRise {
    from { opacity: 0; transform: translateY(40px); }
    to { opacity: 1; transform: translateY(0); }
}

.animate-entrance-rise { animation: entranceRise 800ms ease-out forwards; opacity: 0; }
.delay-1 { animation-delay: 100ms; }

/* Hero Section */
.hero { padding: 20px 12px 32px; }
.hero-title {
    font-size: clamp(2.5rem, 5vw, 4.5rem);
    line-height: 1.02; font-weight: 800; letter-spacing: -3px; margin: 0;
    color: var(--text);
}
.hero-title span {
    display: inline-block;
    background: linear-gradient(90deg, var(--accent-light) 0%, var(--accent-deep) 25%, var(--accent-light) 50%, var(--accent-deep) 75%, var(--accent-light) 100%);
    background-size: 250% auto;
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
    animation: heroShimmer 5s linear infinite;
    text-shadow: 0 0 60px rgba(255, 140, 0, 0.4);
}
@keyframes heroShimmer {
    to { background-position: -250% center; }
}
.hero-subtitle { color: var(--muted-strong); font-size: 1.15rem; margin-top: 16px; max-width: 600px; font-weight: 400; }

/* 3D Hero Emblem - Rotating badge with depth rings & orbiting particles */
.hero-3d {
  position: relative;
  width: 280px;
  height: 280px;
  margin: 0 auto;
  perspective: 800px;
}
/* Grounded contact shadow - without this the emblem reads as flat/pasted-on
   rather than an object actually floating in 3D space above a surface. */
.hero-3d::after {
  content: '';
  position: absolute;
  left: 50%;
  bottom: -18px;
  width: 65%;
  height: 24px;
  transform: translateX(-50%);
  background: radial-gradient(ellipse, rgba(0, 0, 0, 0.5) 0%, transparent 70%);
  border-radius: 50%;
  animation: heroShadowPulse 14s ease-in-out infinite;
  pointer-events: none;
}
@keyframes heroShadowPulse {
  0%, 100% { transform: translateX(-50%) scale(1); opacity: 0.7; }
  50% { transform: translateX(-50%) scale(0.85); opacity: 0.5; }
}
.hero-3d-inner {
  position: absolute;
  inset: 0;
  transform-style: preserve-3d;
  animation: hero3dRotate 20s linear infinite;
}
@keyframes hero3dRotate {
  from { transform: rotateY(0deg) rotateX(15deg); }
  to { transform: rotateY(360deg) rotateX(15deg); }
}

/* Depth rings - layered concentric circles */
.hero-3d-ring {
  position: absolute;
  inset: 0;
  border: 1px solid transparent;
  border-radius: 50%;
  transform-style: preserve-3d;
}
.hero-3d-ring:nth-child(1) { transform: translateZ(0) scale(1); box-shadow: inset 0 0 40px rgba(255, 140, 0, 0.15), 0 0 60px rgba(255, 140, 0, 0.1); }
.hero-3d-ring:nth-child(2) { transform: translateZ(20px) scale(0.85); box-shadow: inset 0 0 30px rgba(255, 179, 64, 0.12), 0 0 40px rgba(255, 179, 64, 0.08); }
.hero-3d-ring:nth-child(3) { transform: translateZ(40px) scale(0.7); box-shadow: inset 0 0 20px rgba(255, 140, 0, 0.1), 0 0 30px rgba(255, 140, 0, 0.06); }
.hero-3d-ring:nth-child(4) { transform: translateZ(60px) scale(0.55); background: radial-gradient(circle at 30% 30%, rgba(255, 179, 64, 0.25), transparent 60%), radial-gradient(circle at 70% 70%, rgba(204, 112, 0, 0.2), transparent 60%); }

/* Rotating face plates */
.hero-3d-face {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  transform-style: preserve-3d;
  opacity: 0.9;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 3.4rem;
}
.hero-3d-face.front {
  transform: translateZ(70px);
  background: linear-gradient(135deg, rgba(255, 140, 0, 0.18), rgba(204, 112, 0, 0.12));
  border: 1px solid rgba(255, 179, 64, 0.3);
  box-shadow: 0 0 80px rgba(255, 140, 0, 0.2), inset 0 0 40px rgba(255, 179, 64, 0.15);
}
.hero-3d-face.back {
  transform: translateZ(-70px) rotateY(180deg);
  background: linear-gradient(135deg, rgba(204, 112, 0, 0.15), rgba(255, 140, 0, 0.1));
  border: 1px solid rgba(255, 140, 0, 0.25);
  box-shadow: 0 0 60px rgba(204, 112, 0, 0.15);
}

/* Orbiting glow particles */
.hero-3d-orbit {
  position: absolute;
  inset: -40px;
  border-radius: 50%;
  border: 1px solid transparent;
  animation: hero3dOrbit 12s linear infinite;
  transform-style: preserve-3d;
}
.hero-3d-orbit:nth-child(1) { animation-duration: 12s; }
.hero-3d-orbit:nth-child(2) { animation-duration: 18s; animation-direction: reverse; }
.hero-3d-orbit:nth-child(3) { animation-duration: 24s; }
@keyframes hero3dOrbit {
  from { transform: rotateZ(0deg) rotateX(60deg) rotateY(30deg); }
  to { transform: rotateZ(360deg) rotateX(60deg) rotateY(30deg); }
}
.hero-3d-dot {
  position: absolute;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: radial-gradient(circle at 30% 30%, #FFD580, #FF8C00);
  box-shadow: 0 0 20px #FF8C00, 0 0 40px rgba(255, 140, 0, 0.6);
  transform-style: preserve-3d;
}
.hero-3d-dot.d1 { top: 0; left: 50%; transform: translateX(-50%) translateZ(0); animation: dotPulse 2s ease-in-out infinite; }
.hero-3d-dot.d2 { top: 20%; right: 5%; transform: translateZ(20px); animation: dotPulse 2.5s ease-in-out infinite 0.3s; }
.hero-3d-dot.d3 { bottom: 15%; left: 8%; transform: translateZ(-10px); animation: dotPulse 3s ease-in-out infinite 0.6s; }
.hero-3d-dot.d4 { bottom: 5%; right: 15%; transform: translateZ(30px); animation: dotPulse 2.2s ease-in-out infinite 0.9s; }
@keyframes dotPulse {
  0%, 100% { opacity: 0.6; transform: scale(1); }
  50% { opacity: 1; transform: scale(1.4); }
}

/* Reduced motion for 3D hero */
@media (prefers-reduced-motion: reduce) {
  .hero-3d-inner, .hero-3d-orbit { animation: none; }
  .hero-3d-dot { animation: none; opacity: 0.7; }
}

/* Card header typography (used inside UploadCard) */
.card-title { font-size: 1.15rem; font-weight: 700; color: var(--text); }
.card-muted { color: var(--muted); font-size: 0.88rem; }

/* Upload Zone */
.upload-zone {
    margin-top: 16px; border: 1px dashed var(--accent);
    border-radius: 20px; padding: 32px 20px; text-align: center;
    background: rgba(255, 140, 0, 0.08); transition: all 0.3s ease;
}
.upload-zone:hover { border-color: var(--accent-light); border-style: solid; background: rgba(255, 140, 0, 0.14); transform: translateY(-2px); }
.upload-icon { font-size: 3rem; margin-bottom: 16px; animation: iconFloat 3s ease-in-out infinite; }
@keyframes iconFloat { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-8px); } }
.upload-caption { color: var(--muted-strong); font-size: 0.95rem; font-weight: 500; }
.file-chip { margin-top: 18px; padding: 16px 20px; border-radius: 16px; background: rgba(255, 140, 0, 0.15); border: 1px solid var(--line); animation: chipEntrance 0.5s ease forwards; opacity: 0; }
@keyframes chipEntrance { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
.file-chip-success { background: rgba(34, 197, 94, 0.15); border-color: rgba(34, 197, 94, 0.35); }
.file-chip-error { background: rgba(239, 68, 68, 0.15); border-color: rgba(239, 68, 68, 0.35); }

/* Quick Analysis cards (chat_box.py) */
.quick-action-3d {
    background: linear-gradient(145deg, rgba(18, 16, 14, 0.85), rgba(18, 16, 14, 0.75));
    border: 1px solid var(--line); border-radius: 20px; padding: 24px; text-align: center;
    cursor: pointer; transition: all 0.3s ease; min-height: 105px;
}
.quick-action-3d:hover { transform: translateY(-4px); border-color: var(--accent-light); box-shadow: 0 20px 50px rgba(255, 140, 0, 0.35); }
.quick-action-3d.loading { opacity: 0.6; border-color: var(--accent); animation: loadingPulse 1.6s ease-in-out infinite; }
@keyframes loadingPulse { 0%, 100% { box-shadow: 0 0 0 rgba(255, 140, 0, 0); } 50% { box-shadow: 0 0 24px rgba(255, 140, 0, 0.4); } }
.quick-action-icon { font-size: 2.2rem; margin-bottom: 12px; }
.quick-action-title { font-weight: 700; font-size: 0.95rem; color: var(--text); margin-bottom: 6px; }
.quick-action-desc { color: var(--muted); font-size: 0.75rem; line-height: 1.5; }

/* Popular Questions side callout (insights_panel.py) */
.side-callout {
    margin-top: 16px; padding: 14px; text-align: center; border-radius: 16px;
    background: linear-gradient(145deg, rgba(255, 140, 0, 0.28), rgba(204, 112, 0, 0.20));
    border: 1px solid rgba(255, 140, 0, 0.28); font-size: 0.85rem; color: #E2E8F0;
}

/* Section Label */
.section-label { color: var(--muted); font-size: 0.75rem; text-transform: uppercase; letter-spacing: 2px; font-weight: 700; margin: 28px 0 16px; position: relative; display: inline-block; }
.section-label::after { content: ''; position: absolute; bottom: -6px; left: 0; width: 40px; height: 2px; background: linear-gradient(90deg, var(--accent), var(--accent-deep)); border-radius: 2px; animation: labelLine 0.6s ease 0.3s forwards; transform: scaleX(0); transform-origin: left; }
@keyframes labelLine { to { transform: scaleX(1); } }

/* Buttons */
div.stButton > button {
    border-radius: 14px; border: 1px solid rgba(255, 140, 0, 0.4);
    background: linear-gradient(135deg, rgba(255, 140, 0, 0.95), rgba(204, 112, 0, 0.95));
    color: white; font-weight: 700; min-height: 44px; transition: all 0.2s ease;
}
div.stButton > button:hover { border-color: var(--accent-light); box-shadow: 0 10px 30px var(--accent-glow); transform: translateY(-2px); }
div.stButton > button:active { transform: scale(0.98); }
div.stButton > button[kind="secondary"] { background: linear-gradient(135deg, rgba(51, 65, 85, 0.9), rgba(30, 41, 59, 0.9)); border-color: var(--line); }

/* Streamlit Overrides */
[data-testid="stFileUploader"] { background: transparent; }
[data-testid="stFileUploaderDropzone"] { background: rgba(18, 16, 14, 0.5) !important; border: 1px dashed var(--accent) !important; border-radius: 20px !important; padding: 32px 20px !important; }
[data-testid="stChatInput"] { background: rgba(18, 16, 14, 0.92) !important; border: 1px solid rgba(255, 140, 0, 0.4) !important; border-radius: 16px !important; }
[data-testid="stChatMessage"] { background: transparent !important; }
div[data-testid="stExpander"] { background: rgba(18, 16, 14, 0.5) !important; border: 1px solid var(--line) !important; border-radius: 16px !important; }

/* Bullet Chart */
.bullet-chart { width: 100%; height: 32px; position: relative; border-radius: 6px; overflow: hidden; box-shadow: inset 0 2px 8px rgba(0,0,0,0.3); }
.bullet-ranges { display: flex; height: 100%; }
.bullet-range { flex: 1; transition: all 0.5s ease; }
.bullet-measure { position: absolute; top: 4px; bottom: 4px; left: 0; background: linear-gradient(135deg, var(--text), var(--muted-strong)); border-radius: 3px; transform-origin: left center; animation: measureGrow 0.8s ease-out forwards; transform: scaleX(0); }
@keyframes measureGrow { to { transform: scaleX(1); } }
.bullet-target { position: absolute; top: 0; bottom: 0; width: 3px; background: var(--text); animation: targetPulse 2s ease-in-out infinite; }
@keyframes targetPulse { 0%, 100% { box-shadow: 0 0 10px var(--text); } 50% { box-shadow: 0 0 20px var(--text), 0 0 30px var(--text); } }
.bullet-labels { display: flex; justify-content: space-between; margin-top: 8px; font-size: 0.65rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.5px; }

/* ATS Pill */
.ats-pill { display: inline-block; padding: 8px 18px; margin-bottom: 12px; border-radius: 999px; background: rgba(34, 197, 94, 0.15); border: 1px solid rgba(34, 197, 94, 0.35); color: #7cf0d4; font-size: 0.85rem; font-weight: 700; animation: pillEntrance 0.5s ease 0.3s forwards; opacity: 0; }
@keyframes pillEntrance { from { opacity: 0; transform: translateY(15px); } to { opacity: 1; transform: translateY(0); } }

/* Sidebar */
.nav-list { margin-top: 4px; }
.nav-item { display: flex; align-items: center; gap: 10px; padding: 12px 16px; border-radius: 14px; font-size: 0.9rem; color: var(--muted-strong); margin-bottom: 4px; transition: all 0.25s ease; border: 1px solid transparent; }
.nav-item:hover { background: rgba(255, 140, 0, 0.15); color: var(--text); transform: translateX(8px); border-color: rgba(255, 140, 0, 0.2); }
.nav-item.active { background: linear-gradient(135deg, rgba(255, 140, 0, 0.35), rgba(204, 112, 0, 0.30)); color: #fff; font-weight: 700; border-color: rgba(255, 140, 0, 0.4); }
.status-pill { display: inline-flex; align-items: center; gap: 8px; padding: 10px 16px; border-radius: 999px; background: rgba(34, 197, 94, 0.12); border: 1px solid rgba(34, 197, 94, 0.25); color: #53e5bf; font-size: 0.8rem; font-weight: 600; animation: pulseGlow 3s ease-in-out infinite; }
@keyframes pulseGlow { 0%, 100% { box-shadow: 0 0 10px rgba(34, 197, 94, 0.3); } 50% { box-shadow: 0 0 20px rgba(34, 197, 94, 0.5); } }
.status-pill.offline { background: rgba(239, 68, 68, 0.12); border-color: rgba(239, 68, 68, 0.25); color: #fca5a5; }
.dot { width: 8px; height: 8px; border-radius: 50%; background: var(--success); box-shadow: 0 0 10px var(--success); animation: dotPulse 2s ease-in-out infinite; }
@keyframes dotPulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.3); } }

.footer { text-align: center; color: var(--muted); font-size: 0.75rem; padding: 24px; }

/* Chat message entrance */
[data-testid="stChatMessage"] { animation: messageEntrance 0.4s ease forwards; opacity: 0; }
@keyframes messageEntrance { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }

/* Scrollbar */
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: var(--bg-deep); }
::-webkit-scrollbar-thumb { background: linear-gradient(180deg, var(--accent), var(--accent-deep)); border-radius: 4px; border: 2px solid var(--bg-deep); }
::-webkit-scrollbar-thumb:hover { background: linear-gradient(180deg, var(--accent-light), var(--accent-deep)); }

/* Reduced Motion */
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; } }

/* Responsive */
@media (max-width: 900px) { .hero-title { font-size: 2.5rem; } }
@media (max-width: 768px) {
  .hero { grid-template-columns: 1fr !important; grid-template-rows: auto 1fr; gap: 24px !important; text-align: center; }
  .hero-3d { width: 220px; height: 220px; margin: 0 auto; }
}
@media (max-width: 480px) {
  .hero-3d { width: 180px; height: 180px; }
}

/* Clickable Sidebar Nav Items matching original .nav-item / .nav-item.active */
[class*="st-key-nav_btn_"] div.stButton > button,
[class*="st-key-nav_active_"] div.stButton > button {
    display: flex !important;
    align-items: center !important;
    justify-content: flex-start !important;
    padding: 10px 16px !important;
    border-radius: 14px !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    color: var(--muted-strong) !important;
    background: transparent !important;
    border: 1px solid transparent !important;
    box-shadow: none !important;
    min-height: 42px !important;
    transition: all 0.25s ease !important;
}
[class*="st-key-nav_btn_"] div.stButton > button p,
[class*="st-key-nav_active_"] div.stButton > button p {
    margin: 0 !important;
    font-size: 0.9rem !important;
    text-align: left !important;
}
[class*="st-key-nav_btn_"] div.stButton > button:hover {
    background: rgba(255, 140, 0, 0.15) !important;
    color: var(--text) !important;
    transform: translateX(8px) !important;
    border-color: rgba(255, 140, 0, 0.2) !important;
    box-shadow: none !important;
}
[class*="st-key-nav_active_"] div.stButton > button {
    background: linear-gradient(135deg, rgba(255, 140, 0, 0.35), rgba(204, 112, 0, 0.30)) !important;
    color: #fff !important;
    font-weight: 700 !important;
    border-color: rgba(255, 140, 0, 0.4) !important;
    box-shadow: none !important;
}
[class*="st-key-nav_active_"] div.stButton > button:hover {
    transform: none !important;
    border-color: rgba(255, 140, 0, 0.55) !important;
}

/* Recruiter Platform Elements (Obsidian & Amber Theme) */
.recruiter-card-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 16px;
    margin-bottom: 10px;
}
.rank-badge {
    display: inline-block;
    padding: 2px 10px;
    margin-right: 6px;
    border-radius: 999px;
    background: linear-gradient(135deg, rgba(255, 140, 0, 0.35), rgba(204, 112, 0, 0.30));
    border: 1px solid rgba(255, 179, 64, 0.45);
    color: #FFD580;
    font-size: 0.82rem;
    font-weight: 800;
}
.skill-chip-wrap {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin: 6px 0 8px;
}
.skill-chip {
    display: inline-block;
    padding: 4px 11px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    background: rgba(255, 140, 0, 0.14);
    border: 1px solid rgba(255, 179, 64, 0.30);
    color: #FFD580;
}
.skill-chip-matched {
    background: rgba(34, 197, 94, 0.14);
    border-color: rgba(34, 197, 94, 0.35);
    color: #7cf0d4;
}
.skill-chip-missing {
    background: rgba(239, 68, 68, 0.14);
    border-color: rgba(239, 68, 68, 0.35);
    color: #fca5a5;
}
.breakdown-row {
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    margin: 8px 0 6px;
    font-size: 0.82rem;
    color: var(--muted-strong);
}
.subtle-divider {
    border: none;
    border-top: 1px solid rgba(255, 179, 64, 0.14);
    margin: 14px 0;
}

/* Dark Obsidian & Amber Widget Overrides for Recruiter Forms & Filters */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input {
    background: rgba(18, 16, 14, 0.88) !important;
    color: var(--text) !important;
    border: 1px solid var(--line) !important;
    border-radius: 12px !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus,
[data-testid="stNumberInput"] input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 1px var(--accent) !important;
}
[data-baseweb="select"] > div {
    background: rgba(18, 16, 14, 0.88) !important;
    border: 1px solid var(--line) !important;
    border-radius: 12px !important;
    color: var(--text) !important;
}
[data-baseweb="tag"] {
    background: rgba(255, 140, 0, 0.25) !important;
    border: 1px solid rgba(255, 179, 64, 0.4) !important;
    color: var(--text) !important;
}
[data-testid="stTabs"] button[role="tab"] {
    color: var(--muted-strong) !important;
    font-weight: 600 !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: var(--accent-light) !important;
    border-bottom-color: var(--accent) !important;
}
[data-testid="stFormSubmitButton"] > button,
[data-testid="stDownloadButton"] > button {
    border-radius: 14px !important;
    border: 1px solid rgba(255, 140, 0, 0.4) !important;
    background: linear-gradient(135deg, rgba(255, 140, 0, 0.95), rgba(204, 112, 0, 0.95)) !important;
    color: white !important;
    font-weight: 700 !important;
    min-height: 44px !important;
}
</style>
""",
    unsafe_allow_html=True,
)

SessionManager.initialize()
api = APIClient()


def backend_online() -> bool:
    return api.health().get("status", "").lower() == "healthy"


def _render_nest_stage():
    """Render the pigeon nest stage - shows idle, thinking, or answering state."""
    from frontend.components import pigeon_stage
    from frontend.utils.session_manager import SessionManager
    from frontend.services.api_client import APIClient
    
    stage_slot = st.empty()
    pending = SessionManager.pop_pending_question()
    
    if not pending:
        with stage_slot.container():
            pigeon_stage.render("idle")
        return
    
    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": pending})
    
    with stage_slot.container():
        pigeon_stage.render("thinking")
    
    # Call the API
    response = APIClient().ask_question(pending)
    
    # Clear quick card loading states
    for key in list(st.session_state.keys()):
        if key.startswith("quick_loading_"):
            st.session_state[key] = False
    
    if response.get("success") is False:
        answer = response.get("message", "The backend could not answer that request.")
        sources = []
    else:
        answer = response.get("answer") or "No answer was returned."
        sources = response.get("sources") or []
    
    # Add assistant message to chat
    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "sources": sources}
    )
    
    with stage_slot.container():
        pigeon_stage.render("answering", answer_text=answer)
    
    # Rerun to show the new message in the chat card
    st.rerun()


# -----------------------------
# Sidebar
# -----------------------------
with st.sidebar:
    sidebar_header_html = f"""<div style="text-align:center;padding:10px 0 18px;">
<div style="font-size:3.2rem; display: inline-block;">
{render_pigeon_emoji_inline(52)}
</div>
<div style="font-size:1.35rem;font-weight:800;">3PigeonAI</div>
<div style="color:#8198c0;font-size:.82rem;margin-top:5px;">Your Career Co-Pilot</div>
</div>"""
    # NOTE: written flush-left, not indented to match surrounding code —
    # required so Streamlit's markdown parser doesn't treat 4+ leading
    # spaces as a code block and print this as literal text (see the same
    # note in components/pigeon_svg.py for the full explanation).
    st.markdown(sidebar_header_html, unsafe_allow_html=True)

    if backend_online():
        st.markdown('<div class="status-pill"><span class="dot"></span> Backend Connected</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="status-pill offline">● Backend Offline</div>', unsafe_allow_html=True)

    active_nav = SessionManager.get_active_nav()

    copilot_items = [
        ("chat", "💬 Chat & Analyze", None),
        ("shortcut_ats", "🎯 ATS Analysis", 0),
        ("shortcut_gap", "🧩 Skill Gap", 1),
        ("shortcut_rewrite", "✍️ Resume Rewrite", 2),
        ("shortcut_interview", "🎤 Interview Prep", 3),
    ]

    for nav_id, label, q_idx in copilot_items:
        is_active = active_nav == "chat" and nav_id == "chat"
        container_key = f"nav_active_{nav_id}" if is_active else f"nav_btn_{nav_id}"
        with st.container(key=container_key):
            if st.button(label, key=f"sidebar_nav_{nav_id}", use_container_width=True):
                SessionManager.set_active_nav("chat")
                if q_idx is not None:
                    q_def = PRIMARY_QUESTIONS[q_idx]
                    if not SessionManager.resume_uploaded():
                        st.session_state["sidebar_nav_notice"] = "Upload your resume first to run this analysis."
                    elif q_def["requires_jd"] and not SessionManager.jd_uploaded():
                        st.session_state["sidebar_nav_notice"] = "Upload a Job Description above to run this analysis."
                    else:
                        SessionManager.queue_question(q_def["question"])
                st.rerun()

    st.markdown("---")
    st.caption("RECRUITER PLATFORM")

    recruiter_items = [
        ("candidates", "📥 Candidate Resumes"),
        ("jobs", "💼 Job Descriptions"),
        ("dashboard", "🏆 Screening Dashboard"),
        ("search", "🔍 Skill Search"),
        ("history", "📜 Application History"),
        ("report", "📑 Project Report (20p)"),
    ]

    for nav_id, label in recruiter_items:
        is_active = active_nav == nav_id
        container_key = f"nav_active_{nav_id}" if is_active else f"nav_btn_{nav_id}"
        with st.container(key=container_key):
            if st.button(label, key=f"sidebar_nav_{nav_id}", use_container_width=True):
                SessionManager.set_active_nav(nav_id)
                st.rerun()

    st.markdown("---")
    st.caption("DOCUMENT STATUS")

    if SessionManager.resume_uploaded():
        st.success(f"✓ {st.session_state.get('resume_name', 'Resume')}")
    else:
        st.warning("Resume not uploaded")

    if SessionManager.jd_uploaded():
        st.success(f"✓ {st.session_state.get('jd_name', 'Job Description')}")
    else:
        st.warning("Job description not uploaded")

    st.markdown("---")

    if st.button("🗑 Clear Conversation", use_container_width=True):
        SessionManager.clear_conversation()
        st.rerun()

# -----------------------------
# Main Content
# -----------------------------

st.markdown(
    """<div class="ambient-orb orb-1"></div>
<div class="ambient-orb orb-2"></div>
<div class="ambient-orb orb-3"></div>""",
    unsafe_allow_html=True,
)

if SessionManager.get_active_nav() == "chat":
    # Hero Section - Two-column layout with 3D emblem
    st.markdown(
        f"""
<div class="hero animate-entrance-rise" style="display: grid; grid-template-columns: 320px 1fr; gap: 48px; align-items: center; padding: 32px 12px 48px;">
<div class="hero-3d" aria-hidden="true">
<div class="hero-3d-inner">
<div class="hero-3d-ring"></div>
<div class="hero-3d-ring"></div>
<div class="hero-3d-ring"></div>
<div class="hero-3d-ring"></div>
<div class="hero-3d-face front">{render_pigeon_emoji_raw(80)}</div>
<div class="hero-3d-face back"></div>
<div class="hero-3d-orbit"><span class="hero-3d-dot d1"></span></div>
<div class="hero-3d-orbit"><span class="hero-3d-dot d2"></span></div>
<div class="hero-3d-orbit"><span class="hero-3d-dot d3"></span></div>
<div class="hero-3d-orbit"><span class="hero-3d-dot d4"></span></div>
</div>
</div>
<div>
<div class="hero-title">Upload. Ask. <span>Get Ahead.</span></div>
<div class="hero-subtitle animate-entrance-rise delay-1">AI-powered insights from your resume and job description</div>
</div>
</div>
""",
        unsafe_allow_html=True,
    )

    nav_notice = st.session_state.pop("sidebar_nav_notice", None)
    if nav_notice:
        st.warning(nav_notice)

    # Upload Cards Row
    col1, col2 = st.columns(2, gap="large")

    with col1:
        with st.container(border=True):
            UploadCard("📄", "Your Resume", "resume").render()

    with col2:
        with st.container(border=True):
            UploadCard("💼", "Job Description", "jd").render()

    # Main Content - Full Width
    # Pigeon Nest Stage - separate card
    with st.container(border=True):
        st.markdown('<div class="section-label">3Pigeon Nest</div>', unsafe_allow_html=True)
        _render_nest_stage()

    # Chat Messages - separate card
    with st.container(border=True):
        ChatBox().render()

        with st.container(border=True):
            InsightsPanel().render()
else:
    RecruiterViews.render(SessionManager.get_active_nav(), api)

st.markdown('<div class="footer">🕊️ 3PigeonAI · LangGraph · RAG · LLM</div>', unsafe_allow_html=True)

# Floating gestures/depth layer - injected once into the parent document,
# survives reruns via their own idempotency checks.
scroll_pigeon.render()
tilt_gestures.render()
