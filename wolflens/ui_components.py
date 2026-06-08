from __future__ import annotations

import base64
import html
import math
import random
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from .i18n import t
from .player_state import compute_player_state_by_phase, death_display_phase, get_death_records
from .player_registry import get_authoritative_players
from .schema import GameConfig


ASSET_DIR = Path(__file__).resolve().parent / "assets"


def svg_to_data_img(svg: str, size: int | None = None, alt: str = "") -> str:
    """Return an HTML img tag with a base64 SVG data URI.

    Streamlit Markdown can expose inline SVG markup in some mixed component
    layouts. A data-uri image is much steadier for mascots and small avatars.
    """
    encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    size_attr = f' width="{size}"' if size else ""
    return (
        f'<img src="data:image/svg+xml;base64,{encoded}"{size_attr} '
        f'alt="{alt}" style="display:block;max-width:100%;height:auto;" />'
    )


def svg_to_data_uri(svg: str) -> str:
    """Return a base64 SVG data URI for embedding inside SVG <image> nodes."""
    encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def _asset_data_uri(filename: str) -> str:
    path = ASSET_DIR / filename
    if not path.exists():
        return ""
    mime = "image/png" if path.suffix.lower() == ".png" else "application/octet-stream"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def _asset_img(filename: str, size: int | None = None, alt: str = "") -> str | None:
    uri = _asset_data_uri(filename)
    if not uri:
        return None
    size_attr = f' width="{size}" height="{size}"' if size else ""
    return (
        f'<img src="{uri}"{size_attr} alt="{html.escape(alt)}" '
        f'style="display:block;max-width:100%;height:auto;object-fit:contain;" />'
    )


# ═════════════════════════════════════════════════════════════════════════════
# Light theme CSS
# ═════════════════════════════════════════════════════════════════════════════

def inject_light_theme() -> None:
    """Inject light/cartoon theme CSS."""
    background_uri = _asset_data_uri("pastel_landscape_wash.png")
    background_rule = (
        f"""
        .stApp::before {{
            content: "";
            position: fixed;
            left: 0;
            right: 0;
            bottom: 0;
            height: 180px;
            background-image: url("{background_uri}");
            background-repeat: no-repeat;
            background-position: center bottom;
            background-size: 100% auto;
            opacity: .72;
            pointer-events: none;
            z-index: 0;
        }}
        """
        if background_uri else ""
    )
    css = """
        <style>
        /* ── Global ── */
        html,
        body,
        #root {
            overflow-y: auto !important;
            overflow-x: hidden !important;
            height: auto !important;
            min-height: 100vh !important;
        }
        .stApp {
            background:
                radial-gradient(circle at 7% 15%, rgba(255, 220, 116, 0.22), transparent 13%),
                radial-gradient(circle at 91% 14%, rgba(165, 205, 255, 0.28), transparent 17%),
                radial-gradient(circle at 50% 72%, rgba(223, 237, 255, 0.34), transparent 28%),
                linear-gradient(180deg, #fcfdff 0%, #f7fbff 48%, #fffaf2 100%);
            overflow-y: auto !important;
            overflow-x: hidden !important;
            height: auto !important;
            min-height: 100vh !important;
        }
        .stApp > header {
            background: transparent;
        }
        .stApp [data-testid="stAppViewContainer"] {
            position: relative;
            z-index: 1;
            overflow-y: auto !important;
            overflow-x: hidden !important;
            height: auto !important;
            min-height: 100vh !important;
        }
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"],
        [data-testid="stVerticalBlock"] {
            overflow: visible !important;
            height: auto !important;
            min-height: 0 !important;
        }
        __BACKGROUND_RULE__
        .block-container {
            width: 96vw;
            max-width: 1680px;
            padding-top: 2.45rem;
            padding-left: 1.5rem;
            padding-right: 1.5rem;
            overflow: visible;
        }
        h1 {
            font-size: 1.62rem;
            font-weight: 700;
            color: #21315f;
            letter-spacing: -0.02em;
        }
        h2 {
            font-size: 1.15rem;
            font-weight: 600;
            color: #3d3d3d;
        }
        h3 {
            font-size: 1rem;
            font-weight: 600;
            color: #4d4d4d;
        }
        hr {
            margin: 0.5rem 0;
            border-color: #e8e5e0;
        }
        p, li, span, div {
            color: #2d2d2d;
        }
        .stCaption {
            color: #888;
        }
        /* ── Buttons ── */
        .stButton > button {
            border-radius: 999px;
            font-weight: 800;
            border: 1px solid #dfe7ff;
            transition: all 0.15s;
            background: linear-gradient(180deg, #ffffff, #f7faff);
            color: #48619d;
            min-height: 48px;
            line-height: 1.2;
            padding: 0.68rem 1.08rem;
            overflow: visible;
            box-shadow: 0 10px 22px rgba(86,112,180,0.10);
        }
        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #5f88ff, #3f72f4);
            color: white;
            border: none;
            box-shadow: 0 12px 26px rgba(64, 116, 244, 0.22);
        }
        .stButton > button[kind="primary"]:hover {
            background: linear-gradient(135deg, #537cff, #3268e7);
        }
        /* ── Text area ── */
        div[data-testid="stTextArea"] textarea {
            border-radius: 14px;
            border: 2px dashed #d8d4ce;
            background: #fdfcfb;
            font-size: 0.9rem;
        }
        div[data-testid="stTextArea"] textarea:focus {
            border-color: #b8b0f0;
            box-shadow: 0 0 0 3px rgba(155,109,255,0.1);
        }
        /* ── File uploader ── */
        section[data-testid="stFileUploader"] {
            border-radius: 16px;
            border: 2px dashed #d0cce8;
            background: #faf9ff;
            padding: 1.5rem;
        }
        /* ── Expander ── */
        details[data-testid="stExpander"] {
            border-radius: 22px;
            border: 1px solid #e5ecff;
            background: rgba(255,255,255,.88);
            box-shadow: 0 10px 24px rgba(86, 112, 180, 0.08);
        }
        /* ── Sidebar (if visible) ── */
        section[data-testid="stSidebar"] {
            background: #f5f3f0;
        }
        /* ── Tabs ── */
        button[data-baseweb="tab"] {
            font-weight: 600;
        }
        /* ── Selectbox ── */
        div[data-baseweb="select"] > div {
            border-radius: 10px;
        }
        /* ── Data editor ── */
        div[data-testid="stDataEditor"] {
            border-radius: 12px;
            overflow: hidden;
        }
        /* ── Card containers ── */
        .wl-card {
            background: white;
            border-radius: 26px;
            padding: 20px;
            margin: 8px 0;
            box-shadow: 0 14px 34px rgba(78,105,165,0.10);
            border: 1px solid #eef3ff;
        }
        .wl-card-soft {
            background: rgba(255,255,255,0.88);
            border-radius: 26px;
            padding: 20px;
            margin: 8px 0;
            border: 1px solid #e7eeff;
            box-shadow: 0 12px 28px rgba(78,105,165,0.08);
        }
        .wl-upload-card {
            background: linear-gradient(180deg, rgba(255,255,255,0.94), rgba(248,251,255,0.9));
            border: 2px dashed #bdd5ff;
            border-radius: 34px;
            padding: 34px 32px;
            box-shadow: 0 18px 42px rgba(86,112,180,0.13);
        }
        .wl-top-shell {
            min-height: 74px;
            display: flex;
            align-items: center;
            overflow: visible;
            padding-top: 4px;
        }
        .wl-brand-title {
            font-size: 2.18rem;
            line-height: 1.05;
            font-weight: 900;
            color: #20305d;
            letter-spacing: 0;
        }
        .wl-brand-subtitle {
            margin-top: 5px;
            color: #7b87a7;
            font-size: .86rem;
            font-weight: 650;
        }
        div[data-testid="stHorizontalBlock"] {
            overflow: visible;
        }
        div[data-testid="column"] {
            overflow: visible;
        }
        .wl-mini-card {
            background: rgba(255,255,255,0.88);
            border: 1px solid #e5ecff;
            border-radius: 20px;
            padding: 14px 16px;
            box-shadow: 0 10px 24px rgba(86,112,180,0.08);
        }
        .wl-subtle {
            color: #7b87a7;
            font-size: 0.82rem;
        }
        .wl-stage-card {
            background: rgba(255,255,255,0.92);
            border: 1px solid #e6eeff;
            border-radius: 30px;
            padding: 18px;
            box-shadow: 0 16px 34px rgba(80,106,170,0.10);
        }
        .wl-chip {
            display:inline-flex;
            align-items:center;
            gap:6px;
            border-radius:999px;
            padding:8px 12px;
            background:#f4f7ff;
            color:#50649a;
            border:1px solid #e0e9ff;
            font-weight:700;
            font-size:.8rem;
            margin:4px 6px 4px 0;
        }
        .wl-output-card {
            background: rgba(255,255,255,.92);
            border-radius: 30px;
            border: 1px solid #e7eeff;
            padding: 18px 20px;
            margin: 12px 0;
            box-shadow: 0 16px 34px rgba(80,106,170,0.10);
        }
        .wl-detail-step {
            display:flex;
            gap:12px;
            align-items:flex-start;
            padding:13px 14px;
            margin:12px 0;
            background:#fbfcff;
            border:1px solid #e7eeff;
            border-radius:18px;
        }
        .wl-detail-step-num {
            width:28px;height:28px;border-radius:50%;
            display:flex;align-items:center;justify-content:center;
            background:#6d8cff;color:white;font-weight:850;flex:0 0 auto;
        }
        </style>
        """.replace("__BACKGROUND_RULE__", background_rule)
    st.markdown(css, unsafe_allow_html=True)


def get_wolf_mascot_svg(size: int = 72) -> str:
    """Small mascot as a base64 img tag for stable Streamlit rendering."""
    reference = _asset_img("wolf_mascot_reference.png", size=size, alt="WolfLens mascot")
    if reference:
        return reference
    s = size
    svg = f"""
    <svg width="{s}" height="{s}" viewBox="0 0 96 96" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="badge" x1="10" y1="8" x2="86" y2="88" gradientUnits="userSpaceOnUse">
          <stop offset="0" stop-color="#f8fbff"/>
          <stop offset="1" stop-color="#eaf2ff"/>
        </linearGradient>
        <linearGradient id="fur" x1="24" y1="15" x2="76" y2="82" gradientUnits="userSpaceOnUse">
          <stop offset="0" stop-color="#7f8da9"/>
          <stop offset="1" stop-color="#4a5873"/>
        </linearGradient>
        <filter id="softShadow" x="-20%" y="-20%" width="140%" height="145%">
          <feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#7d95c8" flood-opacity=".18"/>
        </filter>
      </defs>
      <circle cx="48" cy="49" r="42" fill="url(#badge)" stroke="#d8e5ff" stroke-width="2" filter="url(#softShadow)"/>
      <g filter="url(#softShadow)">
        <path d="M25 38 L20 15 Q20 10 25 13 L41 27 Z" fill="#566782" stroke="#2f3b55" stroke-width="2" stroke-linejoin="round"/>
        <path d="M71 38 L76 15 Q76 10 71 13 L55 27 Z" fill="#566782" stroke="#2f3b55" stroke-width="2" stroke-linejoin="round"/>
        <path d="M26 32 L24 19 L36 29 Z" fill="#ffc9d0" opacity=".95"/>
        <path d="M70 32 L72 19 L60 29 Z" fill="#ffc9d0" opacity=".95"/>
        <path d="M21 49 Q22 28 38 22 Q48 18 58 22 Q74 28 75 49 Q75 74 48 78 Q21 74 21 49 Z" fill="url(#fur)" stroke="#2f3b55" stroke-width="2"/>
        <path d="M30 55 Q33 38 43 35 L39 53 Z" fill="#edf4ff" opacity=".96"/>
        <path d="M66 55 Q63 38 53 35 L57 53 Z" fill="#edf4ff" opacity=".96"/>
        <ellipse cx="48" cy="60" rx="21" ry="16" fill="#fff3ea"/>
        <circle cx="36" cy="48" r="6.4" fill="#172033"/>
        <circle cx="60" cy="48" r="6.4" fill="#172033"/>
        <circle cx="38.2" cy="45.8" r="2" fill="#ffffff"/>
        <circle cx="62.2" cy="45.8" r="2" fill="#ffffff"/>
        <path d="M44 57 Q48 61 52 57" stroke="#172033" stroke-width="2.2" fill="none" stroke-linecap="round"/>
        <path d="M39 66 Q48 72 57 66" stroke="#c78678" stroke-width="2.1" fill="none" stroke-linecap="round"/>
        <circle cx="28" cy="58" r="4" fill="#ffb6c2" opacity=".42"/>
        <circle cx="68" cy="58" r="4" fill="#ffb6c2" opacity=".42"/>
      </g>
      <g transform="translate(61 62)">
        <circle cx="9" cy="9" r="8" fill="none" stroke="#6d8cff" stroke-width="3"/>
        <path d="M15 15 L22 22" stroke="#6d8cff" stroke-width="4" stroke-linecap="round"/>
      </g>
      <path d="M15 72 C9 63 14 57 23 61" fill="none" stroke="#ffcc68" stroke-width="3" stroke-linecap="round" opacity=".75"/>
      <path d="M81 28 l3 5 5 1 -4 3 1 5 -5-3 -5 3 1-5 -4-3 5-1z" fill="#ffd66b" opacity=".9"/>
    </svg>
    """
    return svg_to_data_img(svg, size=size, alt="WolfLens mascot")


def render_brand_header(language: str = "zh") -> None:
    """Render the brand header with native layout and a base64 mascot image."""
    subtitle = "狼人杀复盘与下一步策略辅助工具" if language == "zh" else "Replay review and next-move coaching"
    logo, text = st.columns([0.42, 3.6])
    with logo:
        st.markdown(get_wolf_mascot_svg(64), unsafe_allow_html=True)
    with text:
        st.markdown(f'<div class="wl-brand-title">WolfLens</div><div class="wl-brand-subtitle">{subtitle}</div>', unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════════════════════
# Chibi cartoon avatar SVG generators (12 variants)
# ═════════════════════════════════════════════════════════════════════════════

# Each avatar is a small inline SVG chibi-style head.
# Variants differ by hair color, hairstyle, eye shape, and small accessories.

_CHIBI_VARIANTS = [
    # (hair_color, hair_style, eye_type, accessory)
    # hair_style: "short_boy", "short_girl", "long_straight", "ponytail",
    #             "pigtails", "spiky", "wavy", "bob", "side_bang",
    #             "messy", "twin_tails", "bow_cut"
    # eye_type: "standard", "big", "sharp", "gentle", "round", "cool"
    # accessory: None, "glasses", "bow", "headband", "star_clip", "cap"
    ("#5c3d2e", "short_boy", "standard", None),          # 0: brown hair boy
    ("#1a1a2e", "short_boy", "sharp", "glasses"),         # 1: black hair, glasses
    ("#e8c56d", "long_straight", "gentle", "bow"),        # 2: blonde girl with bow
    ("#c44b3c", "twin_tails", "big", None),               # 3: red hair twin tails
    ("#4a7eb5", "spiky", "cool", "headband"),             # 4: blue hair spiky
    ("#e891b0", "wavy", "round", "star_clip"),            # 5: pink wavy hair
    ("#c0c0d0", "short_girl", "sharp", None),             # 6: silver short
    ("#5a8f6c", "bob", "standard", "glasses"),            # 7: green bob glasses
    ("#7b5ea7", "ponytail", "big", None),                 # 8: purple ponytail
    ("#8b5e3c", "long_straight", "gentle", "bow"),        # 9: chestnut long
    ("#d4782f", "messy", "round", None),                  # 10: orange messy
    ("#2d2d3d", "side_bang", "cool", None),               # 11: dark long side bang
]

_BASE_SKIN = "#fdebd3"
_BLUSH = "#f5c1c1"


def get_chibi_avatar_svg(avatar_index: int = 0, size: int = 56) -> str:
    """Return an inline SVG string for a chibi cartoon avatar.

    Args:
        avatar_index: 0-11, selects which variant to use.
        size: width/height in pixels.
    """
    idx = avatar_index % len(_CHIBI_VARIANTS)
    hair_color, hair_style, eye_type, accessory = _CHIBI_VARIANTS[idx]

    s = size
    cx = s / 2
    cy = s / 2
    head_r = s * 0.35
    face_cy = cy + s * 0.06

    parts = [
        f'<svg width="{s}" height="{s}" viewBox="0 0 {s} {s}" xmlns="http://www.w3.org/2000/svg">',
    ]

    # ── Hair back layer ──
    parts.append(_hair_back(hair_style, cx, face_cy, head_r, hair_color, s))

    # ── Head/face circle ──
    parts.append(
        f'<circle cx="{cx:.1f}" cy="{face_cy:.1f}" r="{head_r:.1f}" '
        f'fill="{_BASE_SKIN}" stroke="#e8c9a0" stroke-width="0.8"/>'
    )

    # ── Blush ──
    blush_r = head_r * 0.18
    blush_off_x = head_r * 0.52
    blush_off_y = head_r * 0.28
    parts.append(
        f'<ellipse cx="{cx - blush_off_x:.1f}" cy="{face_cy + blush_off_y:.1f}" '
        f'rx="{blush_r:.1f}" ry="{blush_r * 0.7:.1f}" fill="{_BLUSH}" opacity="0.45"/>'
    )
    parts.append(
        f'<ellipse cx="{cx + blush_off_x:.1f}" cy="{face_cy + blush_off_y:.1f}" '
        f'rx="{blush_r:.1f}" ry="{blush_r * 0.7:.1f}" fill="{_BLUSH}" opacity="0.45"/>'
    )

    # ── Eyes ──
    parts.append(_eyes(eye_type, cx, face_cy, head_r, s))

    # ── Mouth ──
    mouth_y = face_cy + head_r * 0.42
    parts.append(
        f'<path d="M{cx - 3:.1f},{mouth_y:.1f} Q{cx:.1f},{mouth_y + 2.5:.1f} {cx + 3:.1f},{mouth_y:.1f}" '
        f'stroke="#d4956b" stroke-width="0.8" fill="none" stroke-linecap="round"/>'
    )

    # ── Hair front layer ──
    parts.append(_hair_front(hair_style, cx, face_cy, head_r, hair_color, s))

    # ── Accessory ──
    if accessory:
        parts.append(_accessory(accessory, cx, face_cy, head_r, s))

    parts.append("</svg>")
    return "\n".join(parts)


def _hair_back(style: str, cx: float, cy: float, r: float, color: str, s: float) -> str:
    """Hair behind the head."""
    if style in ("short_boy", "short_girl", "spiky", "messy", "bob", "bow_cut"):
        return (
            f'<ellipse cx="{cx:.1f}" cy="{cy - r * 0.12:.1f}" rx="{r * 1.08:.1f}" '
            f'ry="{r * 1.05:.1f}" fill="{color}"/>'
        )
    elif style in ("long_straight", "ponytail", "side_bang", "wavy"):
        # Hair falls down on sides
        out = [
            f'<ellipse cx="{cx:.1f}" cy="{cy - r * 0.12:.1f}" rx="{r * 1.08:.1f}" '
            f'ry="{r * 1.05:.1f}" fill="{color}"/>',
            f'<rect x="{cx - r * 1.05:.1f}" y="{cy:.1f}" width="{r * 2.1:.1f}" '
            f'height="{r * 0.75:.1f}" fill="{color}" rx="{r * 0.25:.1f}"/>',
        ]
        return "\n".join(out)
    elif style == "twin_tails":
        out = [
            f'<ellipse cx="{cx:.1f}" cy="{cy - r * 0.12:.1f}" rx="{r * 1.08:.1f}" '
            f'ry="{r * 1.05:.1f}" fill="{color}"/>',
            f'<rect x="{cx - r * 0.9:.1f}" y="{cy + r * 0.1:.1f}" width="{r * 0.35:.1f}" '
            f'height="{r * 0.9:.1f}" fill="{color}" rx="2" transform="rotate(-8,{cx - r * 0.7:.1f},{cy + r * 0.1:.1f})"/>',
            f'<rect x="{cx + r * 0.55:.1f}" y="{cy + r * 0.1:.1f}" width="{r * 0.35:.1f}" '
            f'height="{r * 0.9:.1f}" fill="{color}" rx="2" transform="rotate(8,{cx + r * 0.7:.1f},{cy + r * 0.1:.1f})"/>',
        ]
        return "\n".join(out)
    return ""


def _hair_front(style: str, cx: float, cy: float, r: float, color: str, s: float) -> str:
    """Hair bangs / front layer."""
    parts = []
    if style in ("short_boy", "short_girl", "glasses"):
        # Simple bangs arc
        parts.append(
            f'<path d="M{cx - r * 0.95:.1f},{cy - r * 0.2:.1f} '
            f'Q{cx - r * 0.1:.1f},{cy - r * 0.95:.1f} {cx + r * 0.95:.1f},{cy - r * 0.2:.1f}" '
            f'fill="{color}"/>'
        )
    elif style in ("long_straight", "ponytail", "side_bang", "wavy", "bob", "bow_cut"):
        # Fuller bangs with side sweep
        parts.append(
            f'<path d="M{cx - r * 1.02:.1f},{cy - r * 0.15:.1f} '
            f'Q{cx - r * 0.3:.1f},{cy - r * 1.05:.1f} {cx + r * 0.3:.1f},{cy - r * 0.6:.1f} '
            f'Q{cx + r * 1.0:.1f},{cy - r * 0.3:.1f} {cx + r * 1.02:.1f},{cy + r * 0.1:.1f} '
            f'L{cx - r * 0.95:.1f},{cy - r * 0.05:.1f} Z" '
            f'fill="{color}"/>'
        )
    elif style == "twin_tails":
        # Bangs with center part
        parts.append(
            f'<path d="M{cx - r * 0.95:.1f},{cy - r * 0.15:.1f} '
            f'Q{cx - r * 0.5:.1f},{cy - r * 0.7:.1f} {cx:.1f},{cy - r * 0.55:.1f} '
            f'L{cx - r * 0.92:.1f},{cy - r * 0.05:.1f} Z" fill="{color}"/>'
        )
        parts.append(
            f'<path d="M{cx + r * 0.95:.1f},{cy - r * 0.15:.1f} '
            f'Q{cx + r * 0.5:.1f},{cy - r * 0.7:.1f} {cx:.1f},{cy - r * 0.55:.1f} '
            f'L{cx + r * 0.92:.1f},{cy - r * 0.05:.1f} Z" fill="{color}"/>'
        )
    elif style == "spiky":
        # Multiple spiky tufts
        for i in range(5):
            angle = -0.55 + i * 0.27
            tip_cx = cx + r * 1.02 * math.cos(math.pi / 2 + angle)
            tip_cy = cy + r * 1.02 * math.sin(math.pi / 2 + angle)
            base_lx = cx + r * 0.7 * math.cos(math.pi / 2 + angle - 0.12)
            base_ly = cy + r * 0.7 * math.sin(math.pi / 2 + angle - 0.12)
            base_rx = cx + r * 0.7 * math.cos(math.pi / 2 + angle + 0.12)
            base_ry = cy + r * 0.7 * math.sin(math.pi / 2 + angle + 0.12)
            parts.append(
                f'<polygon points="{base_lx:.1f},{base_ly:.1f} {tip_cx:.1f},{tip_cy:.1f} '
                f'{base_rx:.1f},{base_ry:.1f}" fill="{color}"/>'
            )
    elif style == "messy":
        # Irregular wavy bangs
        parts.append(
            f'<path d="M{cx - r * 1.0:.1f},{cy - r * 0.1:.1f} '
            f'Q{cx - r * 0.6:.1f},{cy - r * 0.9:.1f} {cx - r * 0.1:.1f},{cy - r * 0.5:.1f} '
            f'Q{cx + r * 0.35:.1f},{cy - r * 0.85:.1f} {cx + r * 0.75:.1f},{cy - r * 0.35:.1f} '
            f'Q{cx + r * 1.05:.1f},{cy - r * 0.15:.1f} {cx + r * 1.0:.1f},{cy + r * 0.05:.1f} '
            f'L{cx - r * 0.95:.1f},{cy - r * 0.02:.1f} Z" fill="{color}"/>'
        )
    return "\n".join(parts) if parts else ""


def _eyes(eye_type: str, cx: float, cy: float, r: float, s: float) -> str:
    """Generate eyes SVG for the chibi face."""
    eye_y = cy - r * 0.08
    eye_gap = r * 0.36
    eye_w = r * 0.22
    eye_h = r * 0.28

    parts = []

    if eye_type == "big":
        # Large round shiny eyes
        for sign in (-1, 1):
            ex = cx + sign * eye_gap
            # White
            parts.append(
                f'<ellipse cx="{ex:.1f}" cy="{eye_y:.1f}" rx="{eye_w * 1.15:.1f}" '
                f'ry="{eye_h * 1.2:.1f}" fill="white"/>'
            )
            # Iris
            parts.append(
                f'<ellipse cx="{ex:.1f}" cy="{eye_y:.1f}" rx="{eye_w * 0.85:.1f}" '
                f'ry="{eye_h * 0.9:.1f}" fill="#4a3728"/>'
            )
            # Pupil
            parts.append(
                f'<circle cx="{ex:.1f}" cy="{eye_y:.1f}" r="{eye_w * 0.5:.1f}" fill="#1a1a1a"/>'
            )
            # Highlights
            parts.append(
                f'<circle cx="{ex + eye_w * 0.25:.1f}" cy="{eye_y - eye_h * 0.3:.1f}" '
                f'r="{eye_w * 0.23:.1f}" fill="white"/>'
            )
            parts.append(
                f'<circle cx="{ex - eye_w * 0.15:.1f}" cy="{eye_y + eye_h * 0.2:.1f}" '
                f'r="{eye_w * 0.12:.1f}" fill="white" opacity="0.6"/>'
            )
    elif eye_type == "sharp":
        # Angular sharp eyes
        for sign in (-1, 1):
            ex = cx + sign * eye_gap
            parts.append(
                f'<polygon points="{ex - eye_w:.1f},{eye_y:.1f} {ex:.1f},{eye_y - eye_h:.1f} '
                f'{ex + eye_w:.1f},{eye_y:.1f} {ex:.1f},{eye_y + eye_h * 0.3:.1f}" fill="#2a2018"/>'
            )
            parts.append(
                f'<circle cx="{ex + eye_w * 0.15:.1f}" cy="{eye_y - eye_h * 0.25:.1f}" '
                f'r="{eye_w * 0.2:.1f}" fill="white"/>'
            )
    elif eye_type == "gentle":
        # Soft curved eyes (like > < closed happy)
        for sign in (-1, 1):
            ex = cx + sign * eye_gap
            parts.append(
                f'<path d="M{ex - eye_w:.1f},{eye_y + eye_h * 0.2:.1f} '
                f'Q{ex:.1f},{eye_y - eye_h * 0.7:.1f} {ex + eye_w:.1f},{eye_y + eye_h * 0.2:.1f}" '
                f'stroke="#4a3728" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
            )
    elif eye_type == "round":
        # Simple round dot eyes
        for sign in (-1, 1):
            ex = cx + sign * eye_gap
            parts.append(
                f'<circle cx="{ex:.1f}" cy="{eye_y:.1f}" r="{eye_w * 0.55:.1f}" fill="#2a2018"/>'
            )
            parts.append(
                f'<circle cx="{ex + eye_w * 0.12:.1f}" cy="{eye_y - eye_h * 0.2:.1f}" '
                f'r="{eye_w * 0.18:.1f}" fill="white"/>'
            )
    elif eye_type == "cool":
        # Half-lidded cool eyes
        for sign in (-1, 1):
            ex = cx + sign * eye_gap
            parts.append(
                f'<ellipse cx="{ex:.1f}" cy="{eye_y:.1f}" rx="{eye_w:.1f}" '
                f'ry="{eye_h * 0.65:.1f}" fill="#3a2a1a"/>'
            )
            # Eyelid line
            parts.append(
                f'<line x1="{ex - eye_w:.1f}" y1="{eye_y - eye_h * 0.6:.1f}" '
                f'x2="{ex + eye_w:.1f}" y2="{eye_y - eye_h * 0.6:.1f}" '
                f'stroke="#3a2a1a" stroke-width="1.2"/>'
            )
            parts.append(
                f'<circle cx="{ex + eye_w * 0.2:.1f}" cy="{eye_y - eye_h * 0.15:.1f}" '
                f'r="{eye_w * 0.15:.1f}" fill="white" opacity="0.7"/>'
            )
    else:  # standard
        for sign in (-1, 1):
            ex = cx + sign * eye_gap
            parts.append(
                f'<ellipse cx="{ex:.1f}" cy="{eye_y:.1f}" rx="{eye_w:.1f}" '
                f'ry="{eye_h:.1f}" fill="white"/>'
            )
            parts.append(
                f'<ellipse cx="{ex:.1f}" cy="{eye_y:.1f}" rx="{eye_w * 0.65:.1f}" '
                f'ry="{eye_h * 0.7:.1f}" fill="#3a2a1a"/>'
            )
            parts.append(
                f'<circle cx="{ex + eye_w * 0.22:.1f}" cy="{eye_y - eye_h * 0.28:.1f}" '
                f'r="{eye_w * 0.2:.1f}" fill="white"/>'
            )
    return "\n".join(parts)


def _accessory(acc_type: str, cx: float, cy: float, r: float, s: float) -> str:
    """Render accessory on the chibi head."""
    if acc_type == "glasses":
        eye_y = cy - r * 0.08
        eye_gap = r * 0.36
        g_w = r * 0.32
        g_h = r * 0.28
        parts = []
        for sign in (-1, 1):
            ex = cx + sign * eye_gap
            parts.append(
                f'<rect x="{ex - g_w:.1f}" y="{eye_y - g_h:.1f}" width="{g_w * 2:.1f}" '
                f'height="{g_h * 2:.1f}" rx="5" fill="none" stroke="#333" stroke-width="1.5"/>'
            )
        # Bridge
        parts.append(
            f'<line x1="{cx - eye_gap + g_w:.1f}" y1="{eye_y:.1f}" '
            f'x2="{cx + eye_gap - g_w:.1f}" y2="{eye_y:.1f}" stroke="#333" stroke-width="1.2"/>'
        )
        return "\n".join(parts)
    elif acc_type == "bow":
        bx, by = cx, cy - r * 0.78
        return (
            f'<path d="M{bx - 6:.1f},{by:.1f} Q{bx:.1f},{by - 5:.1f} {bx + 6:.1f},{by:.1f} '
            f'Q{bx:.1f},{by + 3:.1f} {bx - 6:.1f},{by:.1f}" fill="#f07090"/>'
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="2" fill="#e04870"/>'
        )
    elif acc_type == "headband":
        return (
            f'<line x1="{cx - r * 0.9:.1f}" y1="{cy - r * 0.55:.1f}" '
            f'x2="{cx + r * 0.9:.1f}" y2="{cy - r * 0.55:.1f}" '
            f'stroke="#ff6b8a" stroke-width="2.5" stroke-linecap="round"/>'
        )
    elif acc_type == "star_clip":
        sx, sy = cx + r * 0.6, cy - r * 0.7
        return (
            f'<polygon points="{sx:.1f},{sy - 4:.1f} {sx + 1.2:.1f},{sy - 1:.1f} '
            f'{sx + 4:.1f},{sy - 0.8:.1f} {sx + 2:.1f},{sy + 1:.1f} '
            f'{sx + 2.8:.1f},{sy + 3.5:.1f} {sx:.1f},{sy + 2:.1f} '
            f'{sx - 2.8:.1f},{sy + 3.5:.1f} {sx - 2:.1f},{sy + 1:.1f} '
            f'{sx - 4:.1f},{sy - 0.8:.1f} {sx - 1.2:.1f},{sy - 1:.1f}" '
            f'fill="#f5c842" stroke="#d4a830" stroke-width="0.4"/>'
        )
    elif acc_type == "cap":
        cap_y = cy - r * 0.55
        return (
            f'<path d="M{cx - r * 0.75:.1f},{cap_y + 4:.1f} '
            f'Q{cx - r * 0.05:.1f},{cap_y - 6:.1f} {cx + r * 0.5:.1f},{cap_y + 2:.1f} '
            f'L{cx + r * 1.15:.1f},{cap_y + 10:.1f} L{cx - r * 0.9:.1f},{cap_y + 10:.1f} Z" '
            f'fill="#e8a840"/>'
        )


def get_avatar_by_player(player_id: str, size: int = 56) -> str:
    """Map a player ID to a deterministic chibi avatar index."""
    if player_id and player_id.startswith("P") and player_id[1:].isdigit():
        num = int(player_id[1:])
        return get_chibi_avatar_svg((num - 1) % 12, size)
    # Hash the player_id string to get a deterministic index
    hash_val = sum(ord(c) for c in (player_id or ""))
    return get_chibi_avatar_svg(hash_val % 12, size)


def bullet_list(items: list[str]) -> None:
    for item in items:
        st.markdown(f"- {item}")


def render_action_groups(groups: dict[str, list[str]]) -> None:
    cols = st.columns(len(groups) or 1)
    for col, (title, items) in zip(cols, groups.items(), strict=False):
        with col:
            st.markdown(f"**{title}**")
            bullet_list(items)


def render_evidence_chip(evidence_id: str, evidence_store: dict, lang: str) -> str:
    card = evidence_store.get(evidence_id)
    if not card:
        return f"{t(lang, 'unknown_evidence')} {evidence_id}"
    return card.short_label


def render_evidence_detail(evidence_card, lang: str) -> None:
    st.markdown(
        f"""
        <div style="border:1px solid #e5e7eb;border-radius:10px;padding:12px;background:#fafafa;margin:6px 0 10px 0;">
        <strong>{evidence_card.short_label}</strong><br/>
        <span style="color:#6b7280;font-size:0.88rem;">{t(lang, 'internal_id')}: {evidence_card.evidence_id} · {t(lang, 'source_event')}: {evidence_card.source_event_id}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    rows = [
        (t(lang, "original_text"), evidence_card.source_text),
        (t(lang, "interpretation"), evidence_card.interpretation),
        (t(lang, "affected_players"), ", ".join(evidence_card.affected_players) or "-"),
        (t(lang, "supports"), ", ".join(evidence_card.supports) or "-"),
        (t(lang, "weakens"), ", ".join(evidence_card.weakens) or "-"),
        (t(lang, "uncertainty"), evidence_card.uncertainty),
        (t(lang, "agent_source"), ", ".join(evidence_card.agent_source) if isinstance(evidence_card.agent_source, list) else str(evidence_card.agent_source)),
    ]
    for label, value in rows:
        st.markdown(f"**{label}**：{value}")


def render_evidence_list(evidence_ids: list[str], evidence_store: dict, lang: str, key_prefix: str, mode: str = "inline_cards") -> None:
    if not evidence_ids:
        st.caption("暂无可展开依据" if lang == "zh" else "No drilldown evidence yet")
        return
    for idx, evidence_id in enumerate(evidence_ids):
        card = evidence_store.get(evidence_id)
        label = render_evidence_chip(evidence_id, evidence_store, lang)
        badge = card.source_event_id if card else evidence_id
        if mode == "expander":
            with st.expander(f"{label} · {badge}", expanded=False):
                if card:
                    render_evidence_detail(card, lang)
                else:
                    st.warning(f"{t(lang, 'unknown_evidence')} {evidence_id}")
        else:
            if hasattr(st, "container"):
                try:
                    container = st.container(border=True)
                except TypeError:
                    container = st.container()
            else:
                container = st
            with container:
                st.markdown(f"**{label}** · `{badge}`")
                if card:
                    render_evidence_detail(card, lang)
                else:
                    st.warning(f"{t(lang, 'unknown_evidence')} {evidence_id}")


def render_compact_report(compact, evidence_store: dict | None = None) -> None:
    evidence_store = evidence_store or {}
    lang = compact.language
    st.subheader(compact.headline)

    st.markdown(f"#### {compact.section_titles.get('takeaways', 'Takeaways')}")
    bullet_list(compact.key_takeaways)
    if compact.confidence_note:
        st.caption(compact.confidence_note)

    st.markdown(f"#### {compact.section_titles.get('risk', 'Player risk')}")
    hidden_cols = {"evidence_ids"}
    visible_rows = [{k: v for k, v in row.items() if k not in hidden_cols} for row in compact.player_risk_cards]
    st.dataframe(visible_rows, use_container_width=True, hide_index=True)
    with st.expander(t(lang, "view_evidence"), expanded=False):
        for idx, row in enumerate(compact.player_risk_cards):
            player = row.get("玩家") or row.get("Player") or f"P{idx + 1}"
            st.markdown(f"**{player}**")
            render_evidence_list(row.get("evidence_ids", []), evidence_store, lang, f"risk-{idx}", mode="inline_cards")

    st.markdown(f"#### {compact.section_titles.get('evidence', 'Evidence')}")
    for idx, item in enumerate(compact.top_evidence):
        evidence_id = item.get("evidence_id")
        title = item.get("证据") or item.get("Evidence") or render_evidence_chip(evidence_id, evidence_store, lang)
        impact = item.get("影响") or item.get("Impact") or ""
        players = item.get("相关玩家") or item.get("Affected players") or ""
        verify = item.get("需要验证") or item.get("Need to verify") or ""
        st.markdown(f"**{idx + 1}. {title}**")
        st.caption(f"{impact} · {players}")
        if evidence_id:
            with st.expander(t(lang, "evidence_details"), expanded=False):
                card = evidence_store.get(evidence_id)
                if card:
                    render_evidence_detail(card, lang)
                else:
                    st.warning(f"{t(lang, 'unknown_evidence')} {evidence_id}")
                if verify:
                    st.markdown(f"**{t(lang, 'view_evidence')}**：{verify}")

    st.markdown(f"#### {compact.section_titles.get('actions', 'Next actions')}")
    render_action_groups(compact.next_actions)


def render_coach_overview(result, lang: str) -> None:
    if lang != "zh":
        render_compact_report(result.compact_report, result.evidence_store)
        return
    conflict = result.conflict_frame
    missing = result.missing_info.items if result.missing_info else []
    st.subheader("一眼复盘")
    if conflict:
        st.markdown(f"### 当前主线：{_conflict_title(conflict)}")
        if conflict.explanation:
            st.caption(conflict.explanation)
        cols = st.columns(4)
        groups = [
            (conflict.side_a_label or "一侧", conflict.side_a_players, "这组玩家在票型或发言上把压力打向这一线。"),
            (conflict.side_b_label or "另一侧", conflict.side_b_players, "这组玩家更靠近另一条票线或身份线。"),
            ("中立/摇摆", conflict.neutral_players, "暂时没有明确站死边，或信息量不够。"),
            ("待复查", conflict.review_priority_players, "不是定狼位，而是推动局势但理由还要补清楚。"),
        ]
        for col, (title, players, empty) in zip(cols, groups, strict=False):
            with col:
                try:
                    box = st.container(border=True)
                except TypeError:
                    box = st.container()
                with box:
                    st.markdown(f"**{title}**")
                    if players:
                        for player in players:
                            detail = _state_reason(result, player)
                            st.markdown(f"- **{player}**：{detail}")
                    else:
                        st.caption(empty)
    reliability, reason = _reliability_note(result, missing)
    st.markdown(f"**当前分析可靠性：{reliability}。** 分析：{reason}")


def render_player_public_states(result, lang: str) -> None:
    if lang != "zh":
        st.subheader("Player Table State")
    else:
        st.subheader("场上玩家状态")
    for idx in range(0, len(result.player_public_states), 3):
        cols = st.columns(min(3, len(result.player_public_states) - idx))
        for col, state in zip(cols, result.player_public_states[idx : idx + 3], strict=False):
            with col:
                try:
                    box = st.container(border=True)
                except TypeError:
                    box = st.container()
                with box:
                    status = {"alive": "存活", "eliminated": "出局", "unknown": "未知"}.get(state.alive_status, state.alive_status)
                    st.markdown(f"**{state.player_id}** · {status}")
                    st.caption(f"当前立场：{state.stance}")
                    st.write(f"动作：{'、'.join(state.action_tags) if state.action_tags else '信息不足'}")
                    st.write(state.attention_reason)
                    st.markdown(f"**建议追问**：{state.suggested_question}")
                    if state.evidence_ids:
                        with st.popover("查看依据" if lang == "zh" else "View evidence"):
                            render_evidence_list(state.evidence_ids, result.evidence_store, lang, f"public-{state.player_id}", mode="inline_cards")


def render_player_advice_selector(result, selected: str, lang: str) -> None:
    st.subheader("选择玩家查看建议" if lang == "zh" else "Choose a Player for Advice")
    advice = result.player_advices.get(selected)
    if not advice and selected != "我自己":
        advice = result.player_advices.get(selected.upper())
    if not advice:
        st.info("暂无这个玩家的建议。" if lang == "zh" else "No advice for this player yet.")
        return
    try:
        box = st.container(border=True)
    except TypeError:
        box = st.container()
    with box:
        st.markdown(f"### {selected}")
        st.markdown(f"**当前处境**：{advice.current_position}")
        st.markdown("**最该补的一句话**")
        st.info(advice.best_next_sentence)
        st.markdown("**最不该说的话**")
        st.warning(advice.avoid_sentence)
        st.markdown("**可选策略**")
        for idx, strategy in enumerate(advice.strategies[:3], start=1):
            st.markdown(f"**{idx}. {strategy.action}**")
            st.write(f"收益：{strategy.benefit}")
            st.write(f"风险：{strategy.risk}")
            if strategy.speech_template:
                st.caption(f"可参考话术：{strategy.speech_template}")
        if advice.tom_effects:
            st.markdown("**ToM 影响**")
            bullet_list(advice.tom_effects)


def render_diagnostics(result, structured: dict, language: str, llm_status: dict | None = None) -> None:
    labels = {
        "zh": {
            "title": "系统诊断信息",
            "agent": "Agent 状态",
            "route": "分析路径说明",
            "raw": "高级结构化数据",
            "missing": "缺失信息",
            "evidence": "证据链与分析详情",
            "counter": "反事实推演",
        },
        "en": {
            "title": "System Diagnostics",
            "agent": "Agent Status",
            "route": "Analysis Path",
            "raw": "Advanced Structured Data",
            "missing": "Missing Information",
            "evidence": "Evidence Details",
            "counter": "Counterfactuals",
        },
    }[language]
    st.subheader(labels["title"])
    with st.expander(labels["agent"], expanded=False):
        if llm_status:
            st.write(f"LLM：{'启用' if llm_status.get('available') else '未配置，使用本地 fallback'}")
            st.write(f"Model：{llm_status.get('model') or '-'}")
            st.write(f"Mode：{llm_status.get('model_mode') or 'base'}")
            if llm_status.get("fallback_reason"):
                st.caption(f"Fallback：{llm_status['fallback_reason']}")
        st.write("LLM Agent：")
        st.json(result.llm_agent_usage, expanded=False)
    with st.expander(labels["route"], expanded=False):
        route = result.routing_decision
        if route:
            st.write(f"situation_type: {route.situation_type}")
            st.write(f"confidence: {route.confidence:.2f}")
            st.write(f"selected_analyzers: {', '.join(route.selected_analyzers)}")
            st.write(f"missing_info_flags: {', '.join(route.missing_info_flags)}")
            st.write(f"requires_tom: {route.requires_tom}")
            st.write(f"requires_counterfactual: {route.requires_counterfactual}")
        if result.critic_notes:
            st.markdown("**Critic notes**")
            bullet_list(result.critic_notes)
    with st.expander(labels["evidence"], expanded=False):
        if result.detailed_report:
            st.markdown("**完整时间线**" if language == "zh" else "**Full timeline**")
            bullet_list(result.detailed_report.full_timeline)
            st.dataframe(result.detailed_report.speech_signals, use_container_width=True, hide_index=True)
    with st.expander(labels["missing"], expanded=False):
        if result.detailed_report:
            bullet_list(result.detailed_report.missing_info)
            bullet_list(result.detailed_report.assumptions)
    with st.expander(labels["counter"], expanded=False):
        if result.detailed_report:
            bullet_list(result.detailed_report.counterfactuals)
    with st.expander(labels["raw"], expanded=False):
        st.json(structured, expanded=False)


def _conflict_title(conflict) -> str:
    if conflict.side_a_label and conflict.side_b_label:
        a = conflict.side_a_label.replace(" 线", "")
        b = conflict.side_b_label.replace(" 线", "")
        if conflict.conflict_type == "claim_conflict":
            return f"{a} vs {b} 身份对跳"
        return f"{a} vs {b} 票型冲突"
    return conflict.explanation or "主线未成型"


def _state_reason(result, player: str) -> str:
    for state in result.player_public_states:
        if state.player_id == player:
            return state.attention_reason
    return "信息不足，先看后续发言和票型。"


def _reliability_note(result, missing: list) -> tuple[str, str]:
    important = [item.message.rstrip("。") for item in missing if item.category in {"blocking", "important"}]
    if not important and result.parse_result and result.parse_result.parse_confidence >= 0.8:
        return "较高", "日志结构比较完整，且关键事件链较清楚。"
    if result.parse_result and result.parse_result.parse_confidence >= 0.55:
        reason = "能看到主线冲突和部分票型，但缺少" + "、".join(important[:3]) if important else "日志仍是概述文本，部分发言不是原文。"
        return "中等", reason
    return "偏低", "玩家、角色或事件链缺失较多，只能给复盘方向，不能给强结论。"


def render_detailed_sections(detailed, structured: dict, language: str) -> None:
    labels = {
        "zh": {
            "details": "证据链与分析详情",
            "missing": "缺失信息与分析假设",
            "counter": "反事实推演",
            "advanced": "高级结构化数据",
            "timeline": "完整时间线",
            "signals": "发言信号",
            "belief": "身份倾向依据",
        },
        "en": {
            "details": "Evidence Chain and Analysis Details",
            "missing": "Missing Information and Assumptions",
            "counter": "Counterfactual Exploration",
            "advanced": "Advanced Structured Data",
            "timeline": "Full timeline",
            "signals": "Speech signals",
            "belief": "Belief rationale",
        },
    }[language]

    with st.expander(labels["details"], expanded=False):
        st.markdown(f"**{labels['timeline']}**")
        bullet_list(detailed.full_timeline)
        st.markdown(f"**{labels['signals']}**")
        st.dataframe(detailed.speech_signals, use_container_width=True, hide_index=True)
        st.markdown(f"**{labels['belief']}**")
        st.dataframe(detailed.belief_analysis, use_container_width=True, hide_index=True)
        if detailed.evidence_cards:
            st.markdown("**Evidence Cards**" if language == "en" else "**证据卡**")
            rows = [card.model_dump() for card in detailed.evidence_cards]
            st.dataframe(rows, use_container_width=True, hide_index=True)

    with st.expander(labels["missing"], expanded=False):
        bullet_list(detailed.missing_info)
        st.markdown("**Assumptions**" if language == "en" else "**分析假设**")
        bullet_list(detailed.assumptions)

    with st.expander(labels["counter"], expanded=False):
        bullet_list(detailed.counterfactuals)

    with st.expander(labels["advanced"], expanded=False):
        st.json(structured, expanded=False)


def render_situation_and_tom(result, lang: str) -> None:
    labels = {
        "zh": {
            "route": "局面识别",
            "mind": "玩家心智画像",
            "strategy": "候选策略 ToM 评估",
            "analyzers": "调用分析器",
            "reason": "识别理由",
            "level": "思考层级",
            "beliefs": "当前倾向/怀疑对象",
            "intents": "可能意图",
            "persuasion": "说服力",
            "exposure": "暴露风险",
            "misunderstanding": "误解风险",
            "adjustment": "更稳表达",
        },
        "en": {
            "route": "Situation Routing",
            "mind": "Player Mind States",
            "strategy": "Candidate Strategy ToM Evaluation",
            "analyzers": "Selected analyzers",
            "reason": "Routing reason",
            "level": "Reasoning level",
            "beliefs": "Current beliefs / suspicions",
            "intents": "Likely intents",
            "persuasion": "Persuasion",
            "exposure": "Exposure risk",
            "misunderstanding": "Misunderstanding risk",
            "adjustment": "Safer wording",
        },
    }[lang]

    with st.expander(labels["route"], expanded=True):
        route = result.routing_decision
        if route:
            c1, c2, c3 = st.columns(3)
            c1.metric("Type" if lang == "en" else "类型", route.situation_type)
            c2.metric("Confidence" if lang == "en" else "置信度", f"{route.confidence:.2f}")
            c3.metric("ToM", "Yes" if route.requires_tom else "No")
            st.write(f"**{labels['analyzers']}**：{', '.join(route.selected_analyzers)}")
            st.write(f"**{labels['reason']}**：{route.reason}")

    with st.expander(labels["mind"], expanded=False):
        minds = list(result.mind_states.values())
        for idx in range(0, len(minds), 3):
            cols = st.columns(min(3, len(minds) - idx))
            for col, mind in zip(cols, minds[idx : idx + 3], strict=False):
                with col:
                    try:
                        box = st.container(border=True)
                    except TypeError:
                        box = st.container()
                    with box:
                        st.markdown(f"**{mind.player_id}**")
                        st.write(f"{labels['level']}: {mind.reasoning_level}")
                        beliefs = mind.current_beliefs[:3] or (["暂无"] if lang == "zh" else ["None yet"])
                        st.caption(f"{labels['beliefs']}: {'; '.join(beliefs)}")
                        intents = mind.likely_intents[:2] or (["暂无"] if lang == "zh" else ["None yet"])
                        st.caption(f"{labels['intents']}: {'; '.join(intents)}")

    with st.expander(labels["strategy"], expanded=False):
        for eval_item in result.tom_evaluations:
            try:
                box = st.container(border=True)
            except TypeError:
                box = st.container()
            with box:
                st.markdown(f"**{eval_item.candidate_action}**")
                c1, c2, c3 = st.columns(3)
                c1.metric(labels["persuasion"], f"{eval_item.persuasion_score:.2f}")
                c2.metric(labels["exposure"], f"{eval_item.exposure_risk:.2f}")
                c3.metric(labels["misunderstanding"], f"{eval_item.misunderstanding_risk:.2f}")
                st.write(eval_item.explanation)
                st.write(f"**{labels['adjustment']}**：{eval_item.recommended_adjustment}")
                st.caption(eval_item.vote_impact)


# ---------------------------------------------------------------------------
# CSV template
# ---------------------------------------------------------------------------

CSV_TEMPLATE = """round,phase,actor,action,target,content
1,day,P1,speech,,我跳预言家，昨晚查验P2是好人
1,day,P4,speech,,我反跳预言家，P1是狼
1,day,P2,vote,P1,我认为P1发言不成立，投P1
1,night,wolf,kill,P3,狼人夜间刀P3
2,day,system,death,P3,P3死亡
2,day,P1,speech,,昨晚查验P5是金水
2,day,P5,vote,P4,我跟P1站边，投P4"""


def get_csv_template() -> str:
    return CSV_TEMPLATE.strip()


# ---------------------------------------------------------------------------
# Step indicator (3 steps)
# ---------------------------------------------------------------------------

def render_step_indicator(current_step: int, language: str = "zh") -> None:
    """Render stable native pill buttons instead of a multiline HTML block."""
    steps_zh = ["输入", "可视化修正", "输出"]
    steps_en = ["Input", "Visualize", "Output"]
    steps = steps_zh if language == "zh" else steps_en

    columns = st.columns(3)
    for index, (column, label) in enumerate(zip(columns, steps, strict=True), start=1):
        active = index == current_step
        done = index < current_step
        icon = "✓" if done else str(index)
        with column:
            st.button(
                f"{icon}  {label}",
                key=f"workflow_step_{index}",
                type="primary" if active else "secondary",
                disabled=True,
                use_container_width=True,
            )
    st.divider()


# ---------------------------------------------------------------------------
# Werewolf table circle SVG v2 — light theme, chibi avatars, 4 arrow types
# ---------------------------------------------------------------------------

# Arrow type colors
_ARROW_COLORS = {
    "vote": "#4a8af4",      # blue
    "protect": "#4ecb71",   # green
    "check": "#9b6dff",     # purple
    "death": "#f2596b",     # red
}


def _get_arrow_type(ev) -> str | None:
    """Determine arrow type from event phase and metadata."""
    csv_action = ev.metadata.get("csv_action", "") if hasattr(ev, "metadata") and ev.metadata else ""
    action = csv_action or ev.phase or ""

    if action in ("vote",) or ev.phase == "vote":
        return "vote"
    if action in ("protect", "save", "guard", "heal"):
        return "protect"
    if action in ("check", "seer", "investigate", "reveal"):
        return "check"
    if action in ("kill", "death", "eliminate") or ev.phase == "death":
        return "death"

    # Speech content may mention votes, exile, protection, or checks as
    # hypotheticals. It should not become a structural table relation unless
    # the parser has already classified the event as a relation/action.
    if ev.phase == "speech":
        return None

    # Fallback: check content keywords
    content = (ev.content or "").lower()
    if any(kw in content for kw in ("投票", "投给", "归票", "vote")):
        return "vote"
    if any(kw in content for kw in ("保护", "守", "救", "protect", "guard", "save")):
        return "protect"
    if any(kw in content for kw in ("查验", "查杀", "金水", "check", "seer", "investigate")):
        return "check"
    if any(kw in content for kw in ("出局", "死亡", "刀", "kill", "death", "die")):
        return "death"

    return None


def summarize_speech_event(event, max_chars: int = 8) -> str:
    """Return a compact table-side speech label derived from public text."""
    content = (event.content or "").strip()
    rules = [
        (("反跳",), "反跳身份"),
        (("跳预言家", "预言家"), "跳预言家"),
        (("查杀",), "报查杀"),
        (("金水",), "报金水"),
        (("强推", "必须投", "归票"), "强推归票"),
        (("暂不站边", "先不要急", "先听", "都要听"), "暂不站边"),
        (("质疑", "不信", "可疑", "像狼"), f"质疑{event.target}" if event.target else "提出质疑"),
        (("表水",), "补充表水"),
        (("保", "银水"), "保人"),
    ]
    for keywords, label in rules:
        if any(keyword in content for keyword in keywords):
            return label[:max_chars]
    if not content:
        return "暂无摘要"
    compact = re.sub(r"\s+", "", content)
    return compact[:max_chars] + ("…" if len(compact) > max_chars else "")


def _vote_dot_label(player: str | None) -> str:
    """Prefer seat numbers inside vote dots while keeping custom names usable."""
    if not player:
        return "?"
    if player.upper().startswith("P") and player[1:].isdigit():
        return player[1:]
    return player[:2]


def generate_werewolf_circle_svg(
    players: list[str],
    alive: list[str],
    dead: list[str],
    frame_events: list,
    phase: str = "day",
    width: int = 1040,
    height: int = 840,
    toggles: dict | None = None,
) -> str:
    """Generate a phase table: speech capsules, vote dots, and public status.

    Vote and death events are intentionally not rendered as arrows. Public
    protection and check relations may use subtle arrows when explicitly
    present in the visible phase slice.

    The layout adapts to the number of players:
      - 6 players: larger avatars (56px), bigger table
      - 9 players: medium avatars (48px)
      - 12 players: smaller avatars (42px), tighter spacing
    """
    if toggles is None:
        toggles = {"vote": True, "protect": True, "check": True, "death": True}

    if not players:
        return ""

    n = len(players)
    cx, cy = width / 2, height / 2

    # ── Adaptive layout based on player count ──
    if n <= 6:
        avatar_size = 68
        table_margin = 98
        legend_w, legend_h = 150, 132
    elif n <= 9:
        avatar_size = 58
        table_margin = 94
        legend_w, legend_h = 142, 126
    else:  # 10+
        avatar_size = 50
        table_margin = 90
        legend_w, legend_h = 132, 118

    avatar_area = avatar_size + 10
    table_r = min(width, height) / 2 - table_margin

    # Light theme palette
    bg = "#fbfdff"
    table_fill = "#ffffff"
    table_stroke = "#cfdcff"
    center_fill = "#ffffff"

    parts = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" height="100%" '
        f'preserveAspectRatio="xMidYMid meet" xmlns="http://www.w3.org/2000/svg" '
        f'style="display:block;max-width:{width}px;max-height:{height}px;">',
        # Background with soft rounded corners
        f'<rect width="{width}" height="{height}" fill="{bg}" rx="28"/>',
        f'<circle cx="{cx - 205:.0f}" cy="{cy - 165:.0f}" r="78" fill="#f2f7ff" opacity=".78"/>',
        f'<circle cx="{cx + 230:.0f}" cy="{cy + 170:.0f}" r="88" fill="#fff6df" opacity=".55"/>',
        # Outer shadow ring
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{table_r + 6:.0f}" fill="none" '
        f'stroke="#dfe8ff" stroke-width="8" opacity="0.62"/>',
        # Table
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{table_r:.0f}" fill="{table_fill}" '
        f'stroke="{table_stroke}" stroke-width="2"/>',
        # Cross lines on table (subtle)
        f'<line x1="{cx - table_r + 35:.0f}" y1="{cy:.0f}" x2="{cx + table_r - 35:.0f}" '
        f'y2="{cy:.0f}" stroke="#e8efff" stroke-width="1"/>',
        f'<line x1="{cx:.0f}" y1="{cy - table_r + 35:.0f}" x2="{cx:.0f}" '
        f'y2="{cy + table_r - 35:.0f}" stroke="#e8efff" stroke-width="1"/>',
    ]

    # Only low-priority public relations remain arrows on the stage table.
    for arrow_type in ("protect", "check"):
        color = _ARROW_COLORS[arrow_type]
        marker_id = f"arr_{arrow_type}"
        parts.append(
            f'<defs><marker id="{marker_id}" markerWidth="9" markerHeight="7" '
            f'refX="9" refY="3.5" orient="auto">'
            f'<polygon points="0 0, 9 3.5, 0 7" fill="{color}"/></marker></defs>'
        )

    votes_by_target: dict[str, list] = {}
    current_deaths: dict[str, tuple[object, dict]] = {}
    for event in frame_events:
        arrow_type = _get_arrow_type(event)
        if phase == "day" and toggles.get("vote", True) and arrow_type == "vote" and event.target in players:
            votes_by_target.setdefault(event.target, []).append(event)
        elif arrow_type == "death":
            for record in get_death_records(event):
                dead_player = record["player"]
                if dead_player in players:
                    current_deaths[dead_player] = (event, record)
    highest_vote_count = max((len(votes) for votes in votes_by_target.values()), default=0)

    involved: set[str] = set()
    for ev in frame_events:
        if ev.actor:
            involved.add(ev.actor)
        if ev.target:
            involved.add(ev.target)

    # Keep only subtle public relation arrows. Votes are dots; deaths are state.
    for ev in frame_events:
        arrow_type = _get_arrow_type(ev)
        explicit_relation = ev.phase != "speech" or ev.metadata.get("display_relation") is True
        if (
            phase != "day"
            or not explicit_relation
            or arrow_type not in ("protect", "check")
            or not toggles.get(arrow_type, True)
        ):
            continue

        color = _ARROW_COLORS[arrow_type]
        stroke_w = 1.8
        if ev.actor in players and ev.target in players:
            ai = players.index(ev.actor)
            ti = players.index(ev.target)
            if ai == ti:
                continue
            a_ang = (ai / n) * 2 * math.pi - math.pi / 2
            t_ang = (ti / n) * 2 * math.pi - math.pi / 2
            offset = avatar_area / 2 + 6
            ax = cx + (table_r - offset) * math.cos(a_ang)
            ay = cy + (table_r - offset) * math.sin(a_ang)
            tx = cx + (table_r - offset) * math.cos(t_ang)
            ty = cy + (table_r - offset) * math.sin(t_ang)

            if arrow_type == "protect":
                dash = 'stroke-dasharray="5,3"'
            else:
                dash = 'stroke-dasharray="3,3"'

            parts.append(
                f'<line x1="{ax:.0f}" y1="{ay:.0f}" x2="{tx:.0f}" y2="{ty:.0f}" '
                f'stroke="{color}" stroke-width="{stroke_w}" {dash} '
                f'marker-end="url(#arr_{arrow_type})" opacity="0.48"/>'
            )
            label_x = (ax + tx) / 2
            label_y = (ay + ty) / 2 - 6
            event_label = html.escape(ev.event_id)
            parts.append(
                f'<rect x="{label_x - 18:.0f}" y="{label_y - 10:.0f}" width="36" height="16" '
                f'rx="8" fill="#ffffff" stroke="{color}" opacity=".96"/>'
            )
            parts.append(
                f'<text x="{label_x:.0f}" y="{label_y + 1:.0f}" text-anchor="middle" '
                f'fill="{color}" font-size="8" font-weight="800">{event_label}</text>'
            )

    # Center legend explains the stage table encoding, not a network graph.
    parts.append(
        f'<rect x="{cx - legend_w / 2:.0f}" y="{cy - legend_h / 2:.0f}" width="{legend_w}" height="{legend_h}" '
        f'rx="24" fill="{center_fill}" stroke="#dfe8ff" stroke-width="1.5" stroke-dasharray="5,5"/>'
    )
    legend_items = [
        ("发言摘要", "#6d8cff", "▭"),
        ("投票圆点", _ARROW_COLORS["vote"], "●"),
        ("公开关系", _ARROW_COLORS["check"], "→"),
        ("死亡状态", _ARROW_COLORS["death"], "╱"),
    ]
    for li, (label, color, glyph) in enumerate(legend_items):
        lx = cx - legend_w / 2 + 16
        ly = cy - legend_h / 2 + 22 + li * 24
        parts.append(
            f'<text x="{lx:.0f}" y="{ly:.0f}" fill="{color}" font-size="15" font-weight="900">{glyph}</text>'
        )
        parts.append(
            f'<text x="{lx + 26:.0f}" y="{ly:.0f}" fill="{color}" font-size="12" font-weight="800">{label}</text>'
        )

    # ── Player avatars on circle ──
    for i, player in enumerate(players):
        angle = (i / n) * 2 * math.pi - math.pi / 2
        px = cx + table_r * math.cos(angle)
        py = cy + table_r * math.sin(angle)

        is_alive = player in alive
        is_dead = player in dead
        is_involved = player in involved

        half_a = avatar_size / 2

        # Avatar background circle
        if is_dead and toggles.get("death", True):
            avatar_bg = "#d4cfc8"
            avatar_stroke = "#b0a8a0"
            sw = 2
        elif is_involved:
            avatar_bg = "#f2f7ff"
            avatar_stroke = "#5f89ff"
            sw = 3
        else:
            avatar_bg = "#f7faff"
            avatar_stroke = "#dbe5ff"
            sw = 1.5

        # Glow ring for involved
        if is_involved:
            parts.append(
                f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{half_a + 5:.0f}" fill="none" '
                f'stroke="#6d8cff" stroke-width="3" opacity="0.35"/>'
            )
        player_votes = votes_by_target.get(player, [])
        if highest_vote_count and len(player_votes) == highest_vote_count:
            parts.append(
                f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{half_a + 9:.0f}" fill="none" '
                f'stroke="#f0a54a" stroke-width="3" opacity="0.62"/>'
            )

        # Avatar clip circle (round crop)
        clip_id = f"clip_player_{i}"
        parts.append(f'<defs><clipPath id="{clip_id}">')
        parts.append(
            f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{half_a:.0f}"/>'
        )
        parts.append('</clipPath></defs>')

        # Use the exact same avatar generator as the speech stream, but embed
        # it as an SVG image. This avoids fragile nested-SVG stripping that can
        # leave the circular node blank in Streamlit's component renderer.
        avatar_uri = svg_to_data_uri(get_avatar_by_player(player, size=avatar_size))
        death_style = 'style="filter:grayscale(1);opacity:.42;"' if is_dead else ""
        parts.append(
            f'<image href="{avatar_uri}" x="{px - half_a:.0f}" y="{py - half_a:.0f}" '
            f'width="{avatar_size}" height="{avatar_size}" clip-path="url(#{clip_id})" '
            f'preserveAspectRatio="xMidYMid meet" {death_style}/>'
        )

        # Player ring (border over avatar)
        parts.append(
            f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{half_a:.0f}" fill="none" '
            f'stroke="{avatar_stroke}" stroke-width="{sw}"/>'
        )

        # Player label below avatar
        label_color = "#888" if is_dead else "#4a4a4a"
        player_label = html.escape(player)
        parts.append(
            f'<rect x="{px - 34:.0f}" y="{py + half_a + 4:.0f}" width="68" height="28" rx="10" fill="#ffffff" '
            f'stroke="#e0e8ff" opacity=".96"/>'
        )
        parts.append(
            f'<text x="{px:.0f}" y="{py + half_a + 12:.0f}" text-anchor="middle" '
            f'fill="{label_color}" font-size="10" font-weight="800">{player_label}</text>'
        )
        status_label = "出局" if is_dead else ("存活" if is_alive else "未知")
        status_color = "#e05555" if is_dead else ("#31a65d" if is_alive else "#8a96b6")
        parts.append(
            f'<text x="{px:.0f}" y="{py + half_a + 24:.0f}" text-anchor="middle" '
            f'fill="{status_color}" font-size="8" font-weight="700">{status_label}</text>'
        )

        speech_events = [
            event for event in frame_events
            if event.phase == "speech" and event.actor == player
        ][:2]
        for speech_index, speech_event in enumerate(speech_events):
            summary = html.escape(summarize_speech_event(speech_event))
            safe_id = html.escape(speech_event.event_id)
            capsule_w = max(52, min(76, 14 + len(summary) * 10))
            badge_x = px + half_a - 2
            badge_y = py - half_a + speech_index * 18
            parts.append(
                f'<g data-kind="speech-summary" data-event-id="{safe_id}">'
                f'<rect x="{badge_x:.0f}" y="{badge_y:.0f}" width="{capsule_w}" height="16" rx="8" '
                f'fill="#eef3ff" stroke="#9db7ff"/>'
            )
            parts.append(
                f'<text x="{badge_x + capsule_w / 2:.0f}" y="{badge_y + 11:.0f}" text-anchor="middle" '
                f'fill="#4a6fc8" font-size="8" font-weight="800">{summary}</text></g>'
            )

        # Votes are small dots around the target player's outer ring.
        for vote_index, vote_event in enumerate(player_votes):
            # Keep vote dots on the opposite side from speech capsules.
            spread_angle = 2.15 + vote_index * 0.48
            dot_r = half_a + 13
            dot_x = px + dot_r * math.cos(spread_angle)
            dot_y = py + dot_r * math.sin(spread_angle)
            voter = html.escape(_vote_dot_label(vote_event.actor))
            safe_actor = html.escape(vote_event.actor or "?")
            safe_target = html.escape(player)
            safe_event = html.escape(vote_event.event_id)
            parts.append(
                f'<g data-kind="vote-dot" data-event-id="{safe_event}" data-voter="{safe_actor}" data-target="{safe_target}">'
                f'<circle cx="{dot_x:.0f}" cy="{dot_y:.0f}" r="9" fill="#ffffff" stroke="{_ARROW_COLORS["vote"]}" stroke-width="2"/>'
                f'<text x="{dot_x:.0f}" y="{dot_y + 3:.0f}" text-anchor="middle" '
                f'fill="{_ARROW_COLORS["vote"]}" font-size="8" font-weight="900">{voter}</text></g>'
            )

        if is_dead:
            current_death = current_deaths.get(player)
            death_event = current_death[0] if current_death else None
            death_label = current_death[1]["label"] if current_death else "出局"
            safe_event = html.escape(death_event.event_id if death_event else "")
            parts.append(
                f'<g data-kind="death-state" data-event-id="{safe_event}">'
                f'<line x1="{px - half_a + 5:.0f}" y1="{py + half_a - 5:.0f}" '
                f'x2="{px + half_a - 5:.0f}" y2="{py - half_a + 5:.0f}" '
                f'stroke="{_ARROW_COLORS["death"]}" stroke-width="5" stroke-linecap="round" opacity=".9"/>'
                f'<rect x="{px - 20:.0f}" y="{py - half_a - 19:.0f}" width="40" height="15" rx="7" '
                f'fill="#fff2f2" stroke="{_ARROW_COLORS["death"]}"/>'
                f'<text x="{px:.0f}" y="{py - half_a - 9:.0f}" text-anchor="middle" '
                f'fill="{_ARROW_COLORS["death"]}" font-size="8" font-weight="900">{death_label}</text></g>'
            )

    parts.append("</svg>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Correction page — render functions
# ---------------------------------------------------------------------------

def render_circle_and_legend(
    players: list[str],
    alive: list[str],
    dead: list[str],
    frame_events: list,
    phase: str,
    toggles: dict,
) -> None:
    """Render the SVG circle diagram."""
    svg = generate_werewolf_circle_svg(
        players=players,
        alive=alive,
        dead=dead,
        frame_events=frame_events,
        phase=phase,
        toggles=toggles,
    )
    if svg:
        components.html(
            f'<div style="width:100%;height:760px;display:flex;justify-content:center;overflow:hidden;">{svg}</div>',
            height=790,
            scrolling=False,
        )


def render_arrow_toggles(language: str, key_prefix: str = "corr") -> dict:
    """Render stage-table display toggles."""
    zh = language == "zh"
    st.caption("显示" if zh else "Display")
    c = st.columns(4)
    toggles = {}
    labels = [
        ("票点" if zh else "Vote dots", "vote"),
        ("公开保护" if zh else "Public protection", "protect"),
        ("公开查验" if zh else "Public check", "check"),
        ("死亡状态" if zh else "Death status", "death"),
    ]
    colors = {"vote": "#4a8af4", "protect": "#4ecb71", "check": "#9b6dff", "death": "#f2596b"}
    for i, (label, key) in enumerate(labels):
        with c[i]:
            toggles[key] = st.toggle(
                f"{label}", value=True, key=f"{key_prefix}_tog_{key}",
                help=f"{'显示/隐藏' if zh else 'Show/hide'} {label}",
            )
    return toggles


def render_legend_row(language: str) -> None:
    """Render a compact legend row showing arrow type colors."""
    zh = language == "zh"
    items = [
        ("legend_vote", "#4a8af4", "vote"),
        ("legend_protect", "#4ecb71", "protect"),
        ("legend_check", "#9b6dff", "check"),
        ("legend_death", "#f2596b", "death"),
    ]
    html_parts = []
    for label_key, color, _ in items:
        label = t(language, label_key)
        html_parts.append(
            f'<span style="display:inline-flex;align-items:center;margin-right:12px;'
            f'font-size:0.78rem;color:#666;">'
            f'<span style="width:10px;height:10px;border-radius:3px;background:{color};'
            f'margin-right:4px;display:inline-block;"></span>{label}</span>'
        )
    st.markdown(
        f'<div style="padding:4px 0;">{"".join(html_parts)}</div>',
        unsafe_allow_html=True,
    )


def render_left_info_panel(frames, idx: int, frame, players: list[str], events: list, language: str) -> None:
    """Render the left-side info panel on the correction page."""
    zh = language == "zh"
    try:
        panel = st.container(border=True)
    except TypeError:
        panel = st.container()
    with panel:
        st.markdown(
            f'<div style="font-size:1.05rem;font-weight:850;color:#3866df;margin-bottom:12px;">'
            f'📄 {"记录信息" if zh else "Record Info"}</div>',
            unsafe_allow_html=True,
        )

        info_rows = [
            ("文件" if zh else "File", "manual_input.txt"),
            (t(language, "left_panel_phase"), _frame_label(frame, language)),
            (t(language, "left_panel_status"), "解析正常" if zh else "Parsed"),
            (t(language, "left_panel_players"), str(len(players))),
            ("当前板子" if zh else "Board", "狼人杀"),
        ]
        for label, value in info_rows:
            st.markdown(
                f"""<div style="display:flex;align-items:center;justify-content:space-between;
                background:#f7faff;border:1px solid #e7eeff;border-radius:14px;padding:10px 12px;margin:9px 0;">
                <span style="color:#7e89aa;font-size:.78rem;">{label}</span>
                <span style="color:#24345f;font-weight:850;font-size:.86rem;">{value}</span>
                </div>""",
                unsafe_allow_html=True,
            )
        st.markdown(
            f'<div style="display:flex;justify-content:center;margin:18px 0 4px;">{get_wolf_mascot_svg(126)}</div>',
            unsafe_allow_html=True,
        )


def render_left_info_panel_phase(
    phases: list[dict], phase_idx: int, current_phase: dict,
    players: list[str], events: list, language: str,
) -> None:
    """Render the phase summary with native components.

    This intentionally avoids a large HTML fragment. The correction screen is
    frequently rerun while editing, so small native blocks are more robust.
    """
    zh = language == "zh"
    try:
        panel = st.container(border=True)
    except TypeError:
        panel = st.container()
    with panel:
        st.markdown(f"### {'记录信息' if zh else 'Record Info'}")

        phase_label = _phase_display_label(current_phase, language)
        board_preset = st.session_state.get("board_preset", "6")
        board_label = get_board_label(board_preset, language)

        info_rows = [
            ("文件" if zh else "File", "manual_input.txt"),
            (t(language, "left_panel_phase"), phase_label),
            (t(language, "left_panel_status"), "解析正常" if zh else "Parsed"),
            (t(language, "left_panel_players"), str(len(players))),
            ("当前板子" if zh else "Board", board_label),
        ]
        for label, value in info_rows:
            st.caption(label)
            st.markdown(f"**{value}**")
        st.caption("只展示当前阶段公开可见事件。" if zh else "Only public events in the selected phase are shown.")


def render_right_correction_panel(
    frame, selected_event, language: str, key_prefix: str = "corr",
) -> dict | None:
    """Render the right-side correction panel. Returns edit result dict or None."""
    zh = language == "zh"

    st.markdown(f"### {'编辑事件' if zh else 'Edit Event'}")
    if selected_event:
        arrow_type = _get_arrow_type(selected_event)
        type_label_map = {"vote": "投票", "protect": "保护", "check": "查验", "death": "出局"}
        type_label = type_label_map.get(arrow_type, selected_event.phase) if arrow_type else selected_event.phase

        st.markdown(f"**{selected_event.actor or '?'} → {selected_event.target or '?'}**")
        st.caption(f"{'类型' if zh else 'Type'}：{type_label} · {selected_event.event_id}")

        # Inline edit form
        return render_event_edit_form(selected_event, language, key_prefix=f"{key_prefix}_sel_evt")
    else:
        st.info(
            "点击左侧玩家、发言卡、票卡或关系记录进行修改。"
            if zh else
            "Click a player, speech card, vote card, or relation row to edit it."
        )
    return None


def render_quick_fix_buttons(language: str, key_prefix: str = "corr") -> str | None:
    """Render quick fix buttons: add, delete, reconnect, clear. Returns action string."""
    zh = language == "zh"
    st.caption(t(language, "right_panel_quick_fix"))
    c1, c2, c3, c4 = st.columns(4)
    action = None
    with c1:
        if st.button(t(language, "right_panel_add"), key=f"{key_prefix}_add", use_container_width=True):
            action = "add"
    with c2:
        if st.button(t(language, "right_panel_delete"), key=f"{key_prefix}_del", use_container_width=True):
            action = "delete"
    with c3:
        if st.button(t(language, "right_panel_reconnect"), key=f"{key_prefix}_rec", use_container_width=True):
            action = "reconnect"
    with c4:
        if st.button(t(language, "right_panel_clear"), key=f"{key_prefix}_clr", use_container_width=True):
            action = "clear"
    return action


# ---------------------------------------------------------------------------
# Frame label helper (shared)
# ---------------------------------------------------------------------------

def _frame_label(frame, language: str) -> str:
    """Natural language frame label."""
    r = frame.round_id
    if r == 0:
        return "开局" if language == "zh" else "Setup"
    if language == "zh":
        return f"第{r}天 白天" if frame.phase == "day" else f"第{r}天 夜晚"
    return f"Day {r}" if frame.phase == "day" else f"Night {r}"


def _all_players(events: list) -> list[str]:
    players = set()
    for ev in events:
        if ev.actor and ev.actor.lower() not in ("system", "wolf", "wolves", "werewolf", "moderator", "gm"):
            players.add(ev.actor)
        if ev.target and ev.target.lower() not in ("system", "wolf", "wolves", "werewolf", "moderator", "gm"):
            players.add(ev.target)
    return sorted(players, key=lambda p: int(p[1:]) if p.startswith("P") and p[1:].isdigit() else 0)


# ---------------------------------------------------------------------------
# Board preset helpers — map board preset to player count & default roles
# ---------------------------------------------------------------------------

_BOARD_PRESETS: dict[str, dict] = {
    "6": {
        "player_count": 6,
        "label_zh": "标准版 · 6人局",
        "label_en": "Standard · 6P",
        "default_roles": {"werewolf": 2, "seer": 1, "witch": 1, "villager": 2},
    },
    "9": {
        "player_count": 9,
        "label_zh": "标准版 · 9人局",
        "label_en": "Standard · 9P",
        "default_roles": {"werewolf": 3, "seer": 1, "witch": 1, "hunter": 1, "villager": 3},
    },
    "12": {
        "player_count": 12,
        "label_zh": "标准版 · 12人局",
        "label_en": "Standard · 12P",
        "default_roles": {"werewolf": 4, "seer": 1, "witch": 1, "hunter": 1, "villager": 5},
    },
}


def get_board_player_count(board_preset: str) -> int:
    """Return the number of players for a given board preset key."""
    preset = _BOARD_PRESETS.get(board_preset)
    return preset["player_count"] if preset else 6


def get_board_label(board_preset: str, language: str = "zh") -> str:
    """Return the human-readable board label."""
    if board_preset == "custom":
        return "自定义板子" if language == "zh" else "Custom board"
    preset = _BOARD_PRESETS.get(board_preset)
    if not preset:
        return f"{board_preset}P"
    return preset["label_zh"] if language == "zh" else preset["label_en"]


def get_board_default_roles(board_preset: str) -> dict[str, int]:
    """Return default role counts for a board preset."""
    preset = _BOARD_PRESETS.get(board_preset)
    return dict(preset["default_roles"]) if preset else {"werewolf": 2, "seer": 1, "witch": 1, "villager": 2}


def build_board_players(
    events: list,
    board_preset: str,
    configured_players: list[str] | None = None,
    player_count: int | None = None,
) -> tuple[list[str], str | None]:
    """Build a bounded ring-chart player list from one authoritative source.

    Returns:
        (players_list, None)
    """
    target_count = player_count or get_board_player_count(board_preset)
    config = GameConfig(players=list(dict.fromkeys(configured_players or [])), roles={})
    result = get_authoritative_players(config, events, player_count=target_count)
    return result["players"], "; ".join(result["warnings"]) or None


def rename_player_references(
    config: GameConfig,
    events: list,
    old_name: str,
    new_name: str,
) -> tuple[GameConfig, list]:
    """Rename one player across editable config and event references.

    Original `content` and `metadata["source_text"]` are intentionally kept
    verbatim so the evidence trail still points to the imported log.
    """
    clean_name = new_name.strip()
    if not clean_name:
        raise ValueError("玩家名字不能为空")
    if clean_name != old_name and clean_name in config.players:
        raise ValueError(f"玩家名字已存在：{clean_name}")

    players = [clean_name if player == old_name else player for player in config.players]
    hidden_roles = {
        (clean_name if player == old_name else player): role
        for player, role in config.hidden_roles.items()
    }
    renamed_config = config.model_copy(
        update={"players": players, "hidden_roles": hidden_roles},
    )
    renamed_events = [
        event.model_copy(
            update={
                "actor": clean_name if event.actor == old_name else event.actor,
                "target": clean_name if event.target == old_name else event.target,
            }
        )
        for event in events
    ]
    return renamed_config, renamed_events


def render_player_edit_form(
    player_name: str,
    alive_status: str,
    language: str = "zh",
    key_prefix: str = "player_edit",
) -> dict | None:
    """Render the focused player editor for the correction sidebar."""
    zh = language == "zh"
    st.markdown(f"### {'编辑玩家' if zh else 'Edit Player'}")
    st.caption(
        "改名会同步到事件引用和最终复盘输入。原始证据文本保持不变。"
        if zh else
        "Renaming updates event references and final report input. Original evidence text is preserved."
    )
    new_name = st.text_input(
        "玩家名字" if zh else "Player name",
        value=player_name,
        key=f"{key_prefix}_name_{player_name}",
    )
    statuses = ["存活", "出局", "未知"] if zh else ["alive", "eliminated", "unknown"]
    normalized_status = alive_status if alive_status in statuses else statuses[2]
    new_status = st.selectbox(
        "当前状态" if zh else "Current status",
        statuses,
        index=statuses.index(normalized_status),
        key=f"{key_prefix}_status_{player_name}",
    )
    c1, c2 = st.columns(2)
    with c1:
        if st.button("保存改名" if zh else "Save name", type="primary", use_container_width=True, key=f"{key_prefix}_save_{player_name}"):
            return {"new_name": new_name, "alive_status": new_status}
    with c2:
        if st.button("取消" if zh else "Cancel", use_container_width=True, key=f"{key_prefix}_cancel_{player_name}"):
            return {"__cancel__": True}
    return None


# ---------------------------------------------------------------------------
# Phase navigation UI
# ---------------------------------------------------------------------------

_ZH_ROUND_LABELS = {0: "零", 1: "一", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六"}


def _phase_display_label(phase: dict, language: str = "zh") -> str:
    """Return a compact, stable phase label for the correction canvas."""
    round_id = int(phase.get("round", 0))
    phase_type = phase.get("phase", "day")
    if language != "zh":
        return f"{'Day' if phase_type == 'day' else 'Night'} {round_id}"
    number = _ZH_ROUND_LABELS.get(round_id, str(round_id))
    return f"第{number}{'天' if phase_type == 'day' else '夜'}"


def render_phase_tabs(
    phases: list[dict],
    current_idx: int,
    language: str = "zh",
    key_prefix: str = "phase",
) -> int | None:
    """Render phase navigation tabs. Returns new index if changed, else None.

    Args:
        phases: List of {'round': int, 'phase': 'day'|'night', 'label': str}
        current_idx: Currently selected phase index
        language: 'zh' or 'en'
        key_prefix: Unique key prefix for buttons
    """
    zh = language == "zh"
    if not phases:
        return None

    total = len(phases)
    idx = max(0, min(current_idx, total - 1))
    current_phase = phases[idx]
    st.markdown(f"### {_phase_display_label(current_phase, language)}")
    st.caption(
        f"{idx + 1}/{total} · "
        + ("已切换到当前阶段画布" if zh else "Current phase canvas")
    )

    nav_cols = st.columns([1, 4, 1])
    new_idx: int | None = None
    with nav_cols[0]:
        if st.button(
            "◀ 上一阶段" if zh else "◀ Prev",
            key=f"{key_prefix}_prev",
            disabled=idx == 0,
            use_container_width=True,
        ):
            new_idx = max(0, idx - 1)
    with nav_cols[2]:
        if st.button(
            "下一阶段 ▶" if zh else "Next ▶",
            key=f"{key_prefix}_next",
            disabled=idx >= total - 1,
            use_container_width=True,
        ):
            new_idx = min(total - 1, idx + 1)

    btn_cols = st.columns(min(total, 8))
    for i, ph in enumerate(phases):
        col_idx = i % len(btn_cols)
        with btn_cols[col_idx]:
            prefix = "✓" if i < idx else ("●" if i == idx else "○")
            label_short = f"{prefix} {_phase_display_label(ph, language)}"
            is_sel = i == idx
            if st.button(
                label_short,
                key=f"{key_prefix}_tab_{i}",
                use_container_width=True,
                type="primary" if is_sel else "secondary",
                disabled=is_sel,
            ):
                new_idx = i

    return new_idx


def _get_phase_events(phase: dict, all_events: list) -> list:
    """Filter events that belong to a given phase.

    Events are matched by round_id and phase (day/night).
    Death events assigned to night phase are re-assigned to day if
    they occur on a day round_id.
    """
    ph_round = phase["round"]
    ph_type = phase["phase"]

    matched: list = []
    for ev in all_events:
        ev_phase = ev.phase
        if ev_phase == "death":
            ev_phase = death_display_phase(ev)

        if ev.round_id == ph_round:
            if ph_type == "night" and ev_phase in ("night", "death", "system"):
                matched.append(ev)
            elif ph_type == "day" and ev_phase not in ("night",):
                matched.append(ev)

    # Night 0 is special: also include round 0 events
    if ph_round == 0 and ph_type == "night":
        for ev in all_events:
            if ev.round_id == 0 and ev not in matched:
                matched.append(ev)

    return matched


def get_correction_phase_events(phase: dict, all_events: list) -> list:
    """Return only publicly visible events for the selected correction phase.

    This is a UI-level safety filter, not a replacement for the future
    pipeline `visible_events` contract. It deliberately avoids later phases
    and hides private actions from an ordinary replay canvas.
    """
    visible = [ev for ev in _get_phase_events(phase, all_events) if ev.public]
    if phase.get("phase") != "night":
        return visible
    return [
        event for event in visible
        if event.phase in ("death", "system")
        or event.metadata.get("public_result") is True
    ]


def _compute_alive_dead_for_phase(
    phase_idx: int,
    phases: list[dict],
    events: list,
    players: list[str] | None = None,
) -> set[str]:
    """Compute public deaths visible through the selected phase."""
    visible_events: list = []
    for i in range(phase_idx + 1):
        visible_events.extend(get_correction_phase_events(phases[i], events))
    state = compute_player_state_by_phase(visible_events, players or _all_players(events), phase_id=str(phase_idx))
    return set(state["dead_players"])


# ---------------------------------------------------------------------------
# Event card rendering (light theme)
# ---------------------------------------------------------------------------

def _render_event_card_with_edit(ev, language: str, key_prefix: str, result: dict) -> None:
    """Render a compact event card with an edit button — light theme."""
    icon_map = {"speech": "💬", "vote": "🗳️", "death": "💀", "night": "🌙", "system": "⚙"}
    icon = icon_map.get(ev.phase, "📌")
    actor = ev.actor or "?"
    content_preview = ""
    if ev.content:
        content_preview = ev.content[:60] + ("…" if len(ev.content) > 60 else "")

    if ev.phase == "vote":
        line = f"{icon} {actor} → {ev.target or '?'}"
    elif ev.phase == "death":
        line = f"{icon} {ev.target or actor} 出局" if language == "zh" else f"{icon} {ev.target or actor} died"
    else:
        line = f"{icon} {actor}"

    if content_preview:
        line += f"  —  {content_preview}"

    c1, c2 = st.columns([10, 1])
    with c1:
        st.caption(line)
    with c2:
        if st.button("✎", key=f"{key_prefix}_e_{ev.event_id}"):
            result["triggered_edit"] = ev.event_id


def _event_display_id(event, phase: dict, index: int) -> str:
    prefix = "D" if phase.get("phase") == "day" else "N"
    return f"#{prefix}{phase.get('round', 0)}-{index:02d}"


def split_phase_events(events: list) -> tuple[list, list, list]:
    """Split current phase events into speech, vote, and other relations."""
    speeches, votes, relations = [], [], []
    for event in events:
        arrow_type = _get_arrow_type(event)
        if event.phase == "speech":
            speeches.append(event)
        elif event.phase == "vote" or arrow_type == "vote":
            votes.append(event)
        else:
            relations.append(event)
    return speeches, votes, relations


def render_speech_stream(events: list, phase: dict, language: str, key_prefix: str = "speech") -> str | None:
    """Render ordered speech cards and return the selected event ID."""
    zh = language == "zh"
    st.markdown(f"### {'发言流' if zh else 'Speech Stream'}")
    if not events:
        st.caption("当前阶段没有公开发言。" if zh else "No public speech in this phase.")
        return None
    selected = None
    for index, event in enumerate(events, start=1):
        with st.container(border=True):
            cols = st.columns([1, 6, 1.4])
            with cols[0]:
                st.markdown(svg_to_data_img(get_avatar_by_player(event.actor or "?", 38), 38, event.actor or "?"), unsafe_allow_html=True)
            with cols[1]:
                st.caption(f"{_event_display_id(event, phase, index)} · {event.actor or '?'}")
                st.markdown(f"**{summarize_speech_event(event)}**")
                st.caption(event.content or ("暂无发言摘要" if zh else "No speech summary"))
            with cols[2]:
                if st.button("查看 / 编辑" if zh else "View / edit", key=f"{key_prefix}_{event.event_id}", use_container_width=True):
                    selected = event.event_id
    return selected


def render_vote_cards(events: list, phase: dict, language: str, key_prefix: str = "vote") -> str | None:
    """Render compact vote cards separate from the speech stream."""
    zh = language == "zh"
    st.markdown(f"### {'投票区' if zh else 'Votes'}")
    if not events:
        st.caption("当前阶段没有公开投票。" if zh else "No public votes in this phase.")
        return None
    selected = None
    columns = st.columns(min(3, len(events)))
    for index, event in enumerate(events, start=1):
        with columns[(index - 1) % len(columns)]:
            with st.container(border=True):
                st.caption(f"票点 · {_event_display_id(event, phase, index)}")
                st.markdown(f"**{_vote_dot_label(event.actor)}号 → {event.target or '?'}**" if zh else f"**{event.actor or '?'} → {event.target or '?'}**")
                if st.button("查看 / 编辑票点" if zh else "View / edit dot", key=f"{key_prefix}_{event.event_id}", use_container_width=True):
                    selected = event.event_id
    return selected


def render_relation_cards(events: list, phase: dict, language: str, key_prefix: str = "relation") -> str | None:
    """Render editable relation rows for checks, protection, deaths, and system events."""
    zh = language == "zh"
    st.markdown(f"### {'关系与公开结果' if zh else 'Relations and Public Results'}")
    if not events:
        st.caption("当前阶段没有其他公开关系事件。" if zh else "No other public relation events.")
        return None
    selected = None
    labels = {"protect": "保护", "check": "查验", "death": "出局", None: "记录"}
    for index, event in enumerate(events, start=1):
        arrow_type = _get_arrow_type(event)
        with st.container(border=True):
            cols = st.columns([5, 1.4])
            with cols[0]:
                label = labels.get(arrow_type, event.phase) if zh else (arrow_type or event.phase)
                st.caption(f"{_event_display_id(event, phase, index)} · {label}")
                st.markdown(f"**{event.actor or '?'} → {event.target or '?'}**")
                if event.content:
                    st.caption(event.content)
            with cols[1]:
                action_text = "查看 / 编辑死亡" if zh and arrow_type == "death" else ("查看 / 编辑" if zh else "View / edit")
                if st.button(action_text, key=f"{key_prefix}_{event.event_id}", use_container_width=True):
                    selected = event.event_id
    return selected


def summarize_public_phase_results(phase: dict, events: list, language: str = "zh") -> str:
    """Summarize only public results from the currently selected phase."""
    zh = language == "zh"
    phase_label = _phase_display_label(phase, language)
    deaths = []
    for event in events:
        if event.phase == "death":
            for record in get_death_records(event):
                player = record["player"]
                if player and player not in deaths:
                    deaths.append(player)
    if phase.get("phase") == "night":
        result = "、".join(deaths) + " 死亡" if deaths else "平安夜"
        return f"{phase_label}公开结果：{result}" if zh else f"{phase_label} public result: {result}"

    votes = [event for event in events if _get_arrow_type(event) == "vote" and event.target]
    if votes:
        counts: dict[str, int] = {}
        for event in votes:
            counts[event.target] = counts.get(event.target, 0) + 1
        highest = max(counts.values())
        leaders = [player for player, count in counts.items() if count == highest]
        vote_result = f"最高票为 {'、'.join(leaders)}（{highest} 票）"
    else:
        vote_result = "暂无公开投票"
    if deaths:
        vote_result += f"；{'、'.join(deaths)} 出局"
    return f"{phase_label}公开结果：{vote_result}" if zh else f"{phase_label} public result: {vote_result}"


def render_public_phase_summary(phase: dict, events: list, language: str = "zh") -> None:
    """Render the current phase result below the stage table."""
    with st.container(border=True):
        st.markdown(f"**{summarize_public_phase_results(phase, events, language)}**")


# ═════════════════════════════════════════════════════════════════════════════
# Output page — Logic chain components
# ═════════════════════════════════════════════════════════════════════════════

def render_logic_chain_personal(result, player: str, language: str = "zh") -> None:
    """Render personal advice as a logic chain: Now → Analysis → Suggest."""
    zh = language == "zh"
    advice = result.player_advices.get(player)
    if not advice and player.upper() in result.player_advices:
        advice = result.player_advices[player.upper()]

    ps_map = {ps.player_id: ps for ps in result.player_public_states}
    ps = ps_map.get(player)
    belief = result.belief_state.beliefs.get(player) if result.belief_state else None
    styled_players = result.styled_outputs.get("players", {}) if result.styled_outputs else {}
    styled = styled_players.get(player) or styled_players.get(player.upper()) or {}
    styled_chain = styled.get("short_chain", [])

    suspicion = belief.suspicion_score if belief else 0.5
    risk_label = "高风险" if suspicion > 0.65 else ("可疑" if suspicion > 0.35 else "安全")
    risk_color = "#e05555" if suspicion > 0.65 else ("#e8a840" if suspicion > 0.35 else "#4ecb71")

    # Player header with chibi avatar
    avatar_html = get_avatar_by_player(player, size=48)
    st.markdown(
        f"""<div style="display:flex;align-items:center;margin-bottom:18px;gap:12px;">
        <div style="width:48px;height:48px;border-radius:50%;overflow:hidden;flex-shrink:0;">
        {avatar_html}</div>
        <div>
        <span style="font-size:1.1rem;font-weight:700;color:#2d2d2d;">{player}</span>
        <span style="display:inline-block;margin-left:8px;background:{risk_color}15;color:{risk_color};
        border-radius:8px;padding:1px 10px;font-size:0.72rem;font-weight:600;">{risk_label}</span>
        </div></div>""",
        unsafe_allow_html=True,
    )

    # Logic chain sections
    now_text = styled_chain[0] if len(styled_chain) >= 3 else advice.current_position if advice else (
        ps.attention_reason if ps else "信息不足，等待更多发言。"
    )

    # Derive reason: look at belief state
    reason_parts = []
    if belief:
        trusted = [p for p, s in belief.trust_score.items() if isinstance(s, (int, float)) and s > 0.6] if hasattr(belief, 'trust_score') and isinstance(belief.trust_score, dict) else []
        suspected = [p for p, s in belief.suspicion_score.items() if isinstance(s, (int, float)) and s > 0.6] if hasattr(belief, 'suspicion_score') and isinstance(belief.suspicion_score, dict) else []
        if trusted:
            reason_parts.append(f"倾向于信任 {', '.join(trusted[:2])}")
        if suspected:
            reason_parts.append(f"对 {', '.join(suspected[:2])} 持有怀疑")
    reason_text = styled_chain[1] if len(styled_chain) >= 3 else "；".join(reason_parts) if reason_parts else "线索分散，需要更多信息确认方向。"

    # Derive suggestion
    suggest_text = ""
    if len(styled_chain) >= 3:
        suggest_text = styled_chain[2]
    elif advice and advice.best_next_sentence:
        suggest_text = advice.best_next_sentence[:120]
    elif advice and advice.strategies:
        suggest_text = advice.strategies[0].action if advice.strategies[0].action else "先听发言，观察票型再决定。"
    else:
        suggest_text = "先盯住 1-2 个关键位置，等待更多信息。"

    _render_logic_section(
        t(language, "logic_now"),
        now_text[:150],
        "#f0ecf8", "#6b4dbf",
    )
    _render_logic_section(
        t(language, "logic_reason"),
        reason_text[:150],
        "#fef6e8", "#b88030",
    )
    _render_logic_section(
        t(language, "logic_suggest"),
        suggest_text[:150],
        "#e8f6ec", "#3d7a4f",
    )

    # Expandable: speech template from strategies
    speech = ""
    if advice:
        for s in advice.strategies:
            if s.speech_template:
                speech = s.speech_template
                break
    if speech:
        with st.expander(t(language, "expand_detail"), expanded=False):
            st.markdown(
                f"""<div style="background:#faf9f6;border-radius:12px;padding:14px 18px;
                border:1px solid #e8e5e0;">
                <div style="color:#888;font-size:0.72rem;margin-bottom:6px;">建议话术</div>
                <div style="color:#3d3d3d;font-size:0.88rem;line-height:1.6;">{speech}</div></div>""",
                unsafe_allow_html=True,
            )
            if advice and advice.avoid_sentence:
                st.markdown(
                    f"""<div style="background:#fff5f5;border-radius:12px;padding:12px 16px;
                    margin-top:8px;border:1px solid #fdd;">
                    <div style="color:#c44;font-size:0.72rem;margin-bottom:4px;">注意避免</div>
                    <div style="color:#a33;font-size:0.85rem;">{advice.avoid_sentence[:150]}</div></div>""",
                    unsafe_allow_html=True,
                )


def render_logic_chain_faction(result, language: str = "zh") -> None:
    """Render wolf-faction advice as a logic chain."""
    zh = language == "zh"
    wolf = result.wolf_analysis

    st.markdown(
        f'<div style="font-size:0.9rem;font-weight:700;color:#c44;margin:16px 0 6px;">'
        f'{"狼人阵营建议" if zh else "Wolf Faction Advice"}</div>',
        unsafe_allow_html=True,
    )

    wolf_opts = wolf.wolf_strategy_options[:2] if wolf and wolf.wolf_strategy_options else []
    wolf_risks = wolf.expected_risk[:2] if wolf and wolf.expected_risk else []

    wolf_str_text = "；".join(
        w.get("action", w if isinstance(w, str) else "")[:80]
        for w in wolf_opts
    ) or "控制信息节奏，避免过早暴露队友。"
    _render_logic_section(
        t(language, "logic_wolf_strength"),
        "可以控制信息流向，引导好人互打。" if zh else "Control the information flow — make good players suspect each other.",
        "#fff0f0", "#c44",
    )
    _render_logic_section(
        t(language, "logic_wolf_play"),
        wolf_str_text,
        "#fef6e8", "#b88030",
    )
    wolf_risk_text = "；".join(
        r.get("risk", r if isinstance(r, str) else "")[:80]
        for r in wolf_risks
    ) or "注意身份暴露风险，做好抗推位的铺垫。"
    _render_logic_section(
        t(language, "logic_wolf_goal"),
        wolf_risk_text,
        "#f0ecf8", "#6b4dbf",
    )

    # Expandable details
    with st.expander(t(language, "expand_detail"), expanded=False):
        if wolf and wolf.wolf_strategy_options:
            st.markdown("**狼人策略选项**" if zh else "**Wolf strategy options**")
            for ws in wolf.wolf_strategy_options[:3]:
                a = ws if isinstance(ws, str) else ws.get("action", str(ws))
                st.caption(f"· {a}")


def render_logic_chain_review(result, language: str = "zh") -> None:
    """Render review summary as a logic chain."""
    zh = language == "zh"
    compact = result.compact_report

    key_clues = compact.key_takeaways[:3] if compact and compact.key_takeaways else ["等待分析数据"]
    confidence = result.human_report.information_completeness[:2] if result.human_report and result.human_report.information_completeness else []

    _render_logic_section(
        t(language, "logic_key_clue"),
        "；".join(clue[:100] for clue in key_clues),
        "#f0ecf8", "#6b4dbf",
    )
    _render_logic_section(
        t(language, "logic_core_judgment"),
        (compact.headline[:150] if compact and compact.headline else "数据不足以做出强判断，建议结合更多信息。"),
        "#fef6e8", "#b88030",
    )

    # Next step: combine from compact report
    next_parts = []
    if compact and compact.next_actions:
        for actions in compact.next_actions.values():
            if actions:
                next_parts.extend(actions[:2])
    next_text = "；".join(next_parts[:3]) if next_parts else "验证关键线索，等待更多事件后再做最终判断。"
    _render_logic_section(
        t(language, "logic_next_step"),
        next_text[:150],
        "#e8f6ec", "#3d7a4f",
    )

    # Expandable: full evidence and risk
    with st.expander(t(language, "expand_detail"), expanded=False):
        if compact and compact.top_evidence:
            st.markdown("**关键证据**" if zh else "**Key evidence**")
            for item in compact.top_evidence[:3]:
                title = item.get("证据") or item.get("Evidence") or ""
                impact = item.get("影响") or item.get("Impact") or ""
                st.caption(f"· {title} — {impact}")

        # Player risk cards
        if compact and compact.player_risk_cards:
            st.markdown("**风险评估**" if zh else "**Risk assessment**")
            for row in compact.player_risk_cards[:6]:
                p = row.get("玩家") or row.get("Player") or "?"
                s = row.get("风险分数") or row.get("Risk score") or "-"
                st.caption(f"· {p}: {s}")

        # Turning points from analysis report
        if result.report and result.report.turning_points:
            st.markdown("**转折点**" if zh else "**Turning points**")
            for tp in result.report.turning_points[:3]:
                desc = tp.get("description", str(tp)) if isinstance(tp, dict) else str(tp)
                st.caption(f"· {desc[:120]}")


def _render_logic_section(title: str, body: str, bg: str, accent: str) -> None:
    """Render a single logic chain section (a colored card)."""
    body_safe = body.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    st.markdown(
        f"""<div style="background:{bg};border-radius:12px;padding:12px 16px;
        margin:6px 0;border-left:3px solid {accent};">
        <div style="font-size:0.72rem;color:{accent};font-weight:700;margin-bottom:4px;">{title}</div>
        <div style="font-size:0.85rem;color:#3d3d3d;line-height:1.5;">{body_safe}</div></div>""",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Event edit form (for timeline confirmation)
# ---------------------------------------------------------------------------

def render_event_edit_form(
    event,
    language: str = "zh",
    key_prefix: str = "edit",
) -> dict | None:
    """Render an inline edit form for a single event — light theme."""
    phases = ["speech", "vote", "death", "night", "system"]

    zh = language == "zh"
    metadata = dict(event.metadata or {})
    col1, col2 = st.columns(2)
    with col1:
        new_round = st.number_input("轮次" if zh else "Round", value=event.round_id, min_value=0, step=1, key=f"{key_prefix}_r_{event.event_id}")
        new_actor = st.text_input("发起玩家" if zh else "Actor", value=event.actor or "", key=f"{key_prefix}_a_{event.event_id}")
    with col2:
        new_phase = st.selectbox("事件类型" if zh else "Event type", phases, index=phases.index(event.phase) if event.phase in phases else 0, key=f"{key_prefix}_ph_{event.event_id}")
        new_target = st.text_input("目标玩家" if zh else "Target", value=event.target or "", key=f"{key_prefix}_t_{event.event_id}")

    new_content = st.text_area("内容" if zh else "Content", value=event.content, key=f"{key_prefix}_c_{event.event_id}", height=80)
    new_public = st.checkbox("公开可见" if zh else "Publicly visible", value=event.public, key=f"{key_prefix}_pub_{event.event_id}")
    source_text = st.text_area(
        "原始证据片段" if zh else "Source evidence text",
        value=str(metadata.get("source_text", event.content)),
        key=f"{key_prefix}_source_{event.event_id}",
        height=70,
    )

    cs1, cs2 = st.columns(2)
    with cs1:
        if st.button("✓ 保存", key=f"{key_prefix}_s_{event.event_id}", type="primary", use_container_width=True):
            return {
                "round_id": new_round,
                "phase": new_phase,
                "actor": new_actor or None,
                "target": new_target or None,
                "content": new_content,
                "public": new_public,
                "metadata": {**metadata, "source_text": source_text},
            }
    with cs2:
        if st.button("取消", key=f"{key_prefix}_x_{event.event_id}", use_container_width=True):
            return {"__cancel__": True}

    return None


def render_add_event_form(frame, language: str = "zh", key_prefix: str = "add") -> dict | None:
    """Render a form to add a new event.

    `frame` can be a TimelineFrame object (with .round_id attribute) or a phase
    dict (with 'round' key).
    """
    # Support both TimelineFrame objects and phase dicts
    if hasattr(frame, 'round_id'):
        default_round = frame.round_id
        default_phase = getattr(frame, 'phase', 'speech')
    else:
        default_round = frame.get("round", 0) if isinstance(frame, dict) else 0
        default_phase = frame.get("phase", "speech") if isinstance(frame, dict) else "speech"

    zh = language == "zh"
    phases = ["speech", "vote", "death", "night", "system"]
    col1, col2 = st.columns(2)
    with col1:
        nr = st.number_input("轮次" if zh else "Round", value=default_round, min_value=0, step=1, key=f"{key_prefix}_r")
        na = st.text_input("发起玩家" if zh else "Actor", value="", key=f"{key_prefix}_a")
    with col2:
        np_ = st.selectbox("事件类型" if zh else "Event type", phases, index=phases.index(default_phase) if default_phase in phases else 0, key=f"{key_prefix}_ph")
        nt = st.text_input("目标玩家" if zh else "Target", value="", key=f"{key_prefix}_t")
    nc = st.text_area("内容" if zh else "Content", value="", key=f"{key_prefix}_c", height=80)
    public = st.checkbox("公开可见" if zh else "Publicly visible", value=True, key=f"{key_prefix}_pub")
    source_text = st.text_area("原始证据片段" if zh else "Source evidence text", value="", key=f"{key_prefix}_source", height=70)
    if st.button("+ 添加", key=f"{key_prefix}_btn", type="primary"):
        return {
            "round_id": nr,
            "phase": np_,
            "actor": na or None,
            "target": nt or None,
            "content": nc,
            "public": public,
            "metadata": {"source_text": source_text or nc},
        }
    return None


def render_event_table_editor(events: list, language: str = "zh") -> list[dict]:
    """Full table editor as advanced fallback."""
    rows = []
    for ev in events:
        rows.append({
            "event_id": ev.event_id, "round_id": ev.round_id, "phase": ev.phase,
            "actor": ev.actor or "", "target": ev.target or "", "content": ev.content,
            "public": ev.public, "source_text": ev.metadata.get("source_text", ev.content),
        })
    return st.data_editor(
        rows,
        column_config={
            "event_id": st.column_config.TextColumn("Event ID", disabled=True),
            "round_id": st.column_config.NumberColumn("Round", min_value=0, step=1),
            "phase": st.column_config.SelectboxColumn("Phase", options=["speech", "vote", "death", "night", "system"]),
            "actor": st.column_config.TextColumn("Actor"),
            "target": st.column_config.TextColumn("Target"),
            "content": st.column_config.TextColumn("Content"),
            "public": st.column_config.CheckboxColumn("Public"),
            "source_text": st.column_config.TextColumn("Source Text"),
        },
        use_container_width=True, hide_index=True, num_rows="dynamic",
        key="evt_table_editor",
    )


# ---------------------------------------------------------------------------
# Advice card (fixed format)
# ---------------------------------------------------------------------------

def render_advice_card(result, player: str, language: str = "zh") -> None:
    """Render advice as a logic chain card — light theme."""
    render_logic_chain_personal(result, player, language)


# ---------------------------------------------------------------------------
# Full review v2 (streamlined: storyline, profiles, risk, next steps)
# ---------------------------------------------------------------------------

def render_full_review_v2(result, language: str = "zh") -> None:
    """Streamlined full review — light theme."""
    compact = result.compact_report
    if not compact:
        return

    zh = language == "zh"

    # --- Headline ---
    st.markdown(
        f"""<div style="background:white;border-radius:16px;padding:20px 24px;margin-bottom:16px;
        box-shadow:0 1px 3px rgba(0,0,0,0.06);">
        <div style="font-size:1.1rem;font-weight:700;color:#2d2d2d;">{compact.headline}</div>
        <div style="color:#888;font-size:0.82rem;margin-top:8px;">{compact.confidence_note}</div></div>""",
        unsafe_allow_html=True,
    )

    # --- Key takeaways ---
    if compact.key_takeaways:
        items_html = "".join(
            f'<li style="color:#4d4d4d;font-size:0.85rem;margin:4px 0;">{t}</li>'
            for t in compact.key_takeaways[:5]
        )
        st.markdown(
            f"""<div style="background:#faf9fd;border-radius:14px;padding:16px 20px;margin-bottom:14px;">
            <div style="color:#888;font-size:0.72rem;margin-bottom:6px;">{"核心要点" if zh else "Key Takeaways"}</div>
            <ul style="margin:0 0 0 16px;padding:0;">{items_html}</ul></div>""",
            unsafe_allow_html=True,
        )

    # --- Player profiles grid ---
    st.markdown(
        f'<div style="color:#888;font-size:0.75rem;margin:10px 0 6px;">{"玩家画像" if zh else "Player Profiles"}</div>',
        unsafe_allow_html=True,
    )
    ps_map = {ps.player_id: ps for ps in result.player_public_states}
    beliefs = result.belief_state.beliefs if result.belief_state else {}

    for idx in range(0, len(result.config.players), 3):
        cols = st.columns(3)
        for col, player in zip(cols, result.config.players[idx : idx + 3], strict=False):
            with col:
                _render_profile_mini(player, ps_map, beliefs, zh)

    # --- Top evidence ---
    st.divider()
    ev_html = ""
    for idx, item in enumerate(compact.top_evidence[:3]):
        title = item.get("证据") or item.get("Evidence") or ""
        impact = item.get("影响") or item.get("Impact") or ""
        ev_html += (
            f'<div style="margin:6px 0;"><span style="color:#2d2d2d;font-weight:600;">{idx + 1}. {title}</span>'
            f'<br><span style="color:#888;font-size:0.78rem;">{impact}</span></div>'
        )
    st.markdown(
        f"""<div style="background:#faf9fd;border-radius:14px;padding:16px 20px;margin-bottom:14px;">
        <div style="color:#888;font-size:0.72rem;margin-bottom:6px;">{"关键证据" if zh else "Key Evidence"}</div>
        {ev_html}</div>""",
        unsafe_allow_html=True,
    )

    # --- Risk ranking ---
    risk_items = sorted(
        [(p, beliefs.get(p).suspicion_score if p in beliefs else 0.5) for p in result.config.players],
        key=lambda x: -x[1],
    )
    risk_html = ""
    for p, score in risk_items:
        color = "#e05555" if score > 0.65 else ("#e8a840" if score > 0.35 else "#4ecb71")
        risk_html += (
            f'<span style="margin-right:12px;color:#4d4d4d;font-size:0.82rem;">'
            f'<span style="display:inline-block;width:8px;height:8px;border-radius:50%;'
            f'background:{color};margin-right:4px;"></span>{p} ({score:.2f})</span>'
        )
    st.markdown(
        f"""<div style="background:#faf9fd;border-radius:14px;padding:16px 20px;margin-bottom:14px;">
        <div style="color:#888;font-size:0.72rem;margin-bottom:6px;">{"风险排序" if zh else "Risk Ranking"}</div>
        <div>{risk_html}</div></div>""",
        unsafe_allow_html=True,
    )

    # --- Next steps ---
    if compact.next_actions:
        actions_html = ""
        for group, actions in compact.next_actions.items():
            if actions:
                actions_html += f'<div style="color:#888;font-size:0.72rem;margin-top:6px;">{group}</div>'
                for a in actions[:3]:
                    actions_html += f'<div style="color:#4d4d4d;font-size:0.82rem;margin:2px 0 2px 12px;">• {a}</div>'
        st.markdown(
            f"""<div style="background:#faf9fd;border-radius:14px;padding:16px 20px;margin-bottom:14px;">
            <div style="color:#888;font-size:0.72rem;margin-bottom:6px;">{"下一步" if zh else "Next Steps"}</div>
            {actions_html}</div>""",
            unsafe_allow_html=True,
        )


def _render_profile_mini(player: str, ps_map: dict, beliefs: dict, zh: bool) -> None:
    ps = ps_map.get(player)
    belief = beliefs.get(player)
    status = "存活" if (ps and ps.alive_status == "alive") else "出局"
    stance = ps.stance if ps else "?"
    actions = " · ".join(ps.action_tags[:2]) if ps and ps.action_tags else "-"
    score = belief.suspicion_score if belief else 0.5
    color = "#e05555" if score > 0.65 else ("#e8a840" if score > 0.35 else "#4ecb71")

    # Mini chibi avatar
    avatar_html = get_avatar_by_player(player, size=32)

    st.markdown(
        f"""<div style="background:white;border-radius:12px;padding:10px 12px;margin:4px 0;
        box-shadow:0 1px 2px rgba(0,0,0,0.04);display:flex;align-items:center;gap:8px;">
        <div style="width:32px;height:32px;border-radius:50%;overflow:hidden;flex-shrink:0;">
        {avatar_html}</div>
        <div style="flex:1;min-width:0;">
        <span style="color:#2d2d2d;font-weight:700;font-size:0.82rem;">{player}</span>
        <span style="color:#888;font-size:0.7rem;margin-left:4px;">{status}</span>
        <span style="float:right;font-size:0.72rem;">
        <span style="display:inline-block;width:7px;height:7px;border-radius:50%;background:{color};margin-right:2px;"></span>{score:.2f}</span>
        <br><span style="color:#888;font-size:0.72rem;">站边 {stance} · {actions}</span></div></div>""",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Backward-compatible wrappers (keep old function signatures available)
# ---------------------------------------------------------------------------

def render_player_profile_cards(result, language: str = "zh") -> None:
    """Backward-compatible wrapper — delegates to mini profiles in review v2."""
    ps_map = {ps.player_id: ps for ps in result.player_public_states}
    beliefs = result.belief_state.beliefs if result.belief_state else {}
    zh = language == "zh"
    for idx in range(0, len(result.config.players), 2):
        cols = st.columns(2)
        for col, player in zip(cols, result.config.players[idx : idx + 2], strict=False):
            with col:
                _render_profile_mini(player, ps_map, beliefs, zh)


def render_full_review(result, language: str = "zh") -> None:
    """Backward-compatible wrapper."""
    render_full_review_v2(result, language)


def render_output_mode_tabs(result, language: str = "zh") -> None:
    """Backward-compatible wrapper — render advice + review as tabs."""
    tab_labels = ["下一步建议", "整局复盘"] if language == "zh" else ["Next Advice", "Full Review"]
    tab1, tab2 = st.tabs(tab_labels)
    with tab1:
        advice_opts = result.config.players
        sel = st.selectbox("选择玩家" if language == "zh" else "Select player", advice_opts)
        render_advice_card(result, sel, language)
    with tab2:
        render_full_review_v2(result, language)
