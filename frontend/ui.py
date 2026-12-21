"""Streamlit user interface for RuneSmith."""
import base64
import html
import os
from pathlib import Path

import requests
import streamlit as st

API_URL = os.getenv("RUNESMITH_API_URL", "http://127.0.0.1:8000").rstrip("/")
REALMS = [
    "Enchanted Forest",
    "Ancient Ruins",
    "Frozen Wasteland",
    "Crystal Desert",
    "Underwater Kingdom",
    "Shadow Realm",
    "Floating Islands",
    "Dragon Citadel",
]
TIER_NAMES = {
    1: "Beginner",
    2: "Easy",
    3: "Intermediate",
    4: "Hard",
    5: "Expert",
}
BACKGROUND_GIF = Path(__file__).resolve().parents[1] / "Cinematic Ember Mist Loop.gif"
BACKGROUND_IMAGE = ""
if BACKGROUND_GIF.is_file():
    encoded_background = base64.b64encode(BACKGROUND_GIF.read_bytes()).decode("ascii")
    BACKGROUND_IMAGE = f'url("data:image/gif;base64,{encoded_background}")'


def _render_task(task: dict) -> None:
    with st.container(border=True):
        st.markdown(
            f"**{html.escape(str(task.get('icon') or '🗺️'))} "
            f"{html.escape(str(task.get('title', 'Quest task')))}**"
        )
        st.write(task.get("description", ""))
        st.markdown(f"**Action:** {task.get('action', '')}")


def _render_character(character: dict) -> None:
    with st.container(border=True):
        name = html.escape(str(character.get("name", "Unknown character")))
        icon = html.escape(str(character.get("icon") or "🧙"))
        st.markdown(f"### {icon} {name}")
        st.caption(character.get("role", "Quest character"))
        st.write(character.get("description", ""))
        if character.get("personality"):
            st.markdown(f"*Personality:* {character['personality']}")
        if character.get("affiliation"):
            st.caption(f"Affiliation · {character['affiliation']}")


def _render_entity(item: dict, fallback_icon: str) -> None:
    with st.container(border=True):
        name = html.escape(str(item.get("name", "Quest detail")))
        icon = html.escape(str(item.get("icon") or fallback_icon))
        st.markdown(f"**{icon} {name}**")
        st.write(item.get("description", ""))
        if item.get("threat"):
            st.caption(f"Threat · {item['threat']}")
        if item.get("category"):
            st.caption(f"Category · {item['category']}")


st.set_page_config(
    page_title="RuneSmith | Quest Generator",
    page_icon="🧙",
    layout="centered",
)

st.markdown(
    """
    <style>
    :root {
        color-scheme: dark;
        --forest: #12231d;
        --panel: #1d332a;
        --panel-soft: #243c32;
        --gold: #d3b47a;
        --gold-bright: #e6ca91;
        --ink: #f4f0e5;
        --muted: #b7c3b9;
        --line: rgba(224, 214, 183, .16);
    }
    [data-testid="stAppViewContainer"] {
        background-color: #101b17;
        background-image:
            linear-gradient(140deg, rgba(13, 30, 23, .79), rgba(13, 25, 21, .87)),
            __BACKGROUND_IMAGE__;
        background-size: cover;
        background-position: center center;
        background-repeat: no-repeat;
        background-attachment: fixed;
        color: var(--ink);
    }
    [data-testid="stHeader"] { background: transparent; }
    .block-container {
        max-width: 980px;
        padding: 2rem 1.5rem 4rem;
    }
    h1, h2, h3, h4, p, label, [data-testid="stMarkdownContainer"] {
        color: var(--ink);
    }
    h1, h2, h3 { letter-spacing: -.025em; }
    [data-testid="stCaptionContainer"] p,
    [data-testid="stWidgetLabel"] p { color: var(--muted) !important; }
    .brand-row {
        display: flex;
        align-items: center;
        gap: .85rem;
        margin: .4rem 0 2rem;
    }
    .brand-mark {
        display: grid;
        place-items: center;
        width: 46px;
        height: 46px;
        border: 1px solid rgba(230, 202, 145, .55);
        border-radius: 15px;
        background: linear-gradient(145deg, #314d3d, #1d332a);
        color: var(--gold-bright);
        font-size: 1.5rem;
        box-shadow: 0 8px 24px rgba(0, 0, 0, .22);
    }
    .brand-name { font: 700 1.35rem/1.2 sans-serif; color: var(--ink); }
    .brand-tagline { margin-top: .2rem; color: var(--muted); font-size: .88rem; }
    .eyebrow {
        margin-bottom: .35rem;
        color: var(--gold-bright);
        font-size: .72rem;
        font-weight: 750;
        letter-spacing: .14em;
        text-transform: uppercase;
    }
    .intro-title { margin: 0; font-size: clamp(2rem, 5vw, 3.1rem); line-height: 1.06; }
    .intro-copy { margin: .55rem 0 1.5rem; color: var(--muted); font-size: 1rem; }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color: var(--line) !important;
        border-radius: 18px !important;
        background: linear-gradient(145deg, rgba(35, 59, 49, .96), rgba(27, 47, 39, .96));
        box-shadow: 0 16px 38px rgba(0, 0, 0, .13);
    }
    div[data-testid="stSelectbox"] [data-baseweb="select"] > div {
        min-height: 44px;
        border-color: rgba(224, 214, 183, .25);
        border-radius: 10px;
        background-color: #172a22;
    }
    [data-testid="stSlider"] [data-baseweb="slider"] { padding-top: .4rem; }
    [data-testid="stSlider"] [role="slider"] { background: var(--gold-bright); }
    [data-testid="stSlider"] [data-testid="stTickBar"] { background: var(--gold); }
    .tier-chip {
        display: inline-block;
        margin-top: .35rem;
        padding: .3rem .65rem;
        border: 1px solid rgba(230, 202, 145, .3);
        border-radius: 999px;
        background: rgba(211, 180, 122, .1);
        color: var(--gold-bright);
        font-size: .78rem;
        font-weight: 650;
    }
    .stButton > button[kind="primary"],
    [data-testid="stBaseButton-primary"] {
        min-height: 46px;
        border: 1px solid #e0c58e;
        border-radius: 11px;
        background: linear-gradient(110deg, #d5b77d, #c8a86c);
        color: #1e2b23;
        font-weight: 750;
        transition: filter .15s ease;
    }
    .stButton > button[kind="primary"]:hover,
    [data-testid="stBaseButton-primary"]:hover {
        border-color: var(--gold-bright);
        filter: brightness(1.07);
        color: #17231d;
    }
    [data-testid="stImage"] img { border-radius: 15px; }
    .section-label {
        margin: .35rem 0 .85rem;
        color: var(--gold-bright);
        font-size: .76rem;
        font-weight: 750;
        letter-spacing: .13em;
        text-transform: uppercase;
    }
    .quest-title { margin: 0 0 .35rem; font-size: clamp(1.55rem, 4vw, 2.1rem); }
    .quest-meta { color: var(--muted); font-size: .9rem; }
    .stExpander {
        overflow: hidden;
        border: 1px solid var(--line) !important;
        border-radius: 12px !important;
        background: rgba(35, 59, 49, .72);
    }
    [data-testid="stAlert"] { border-radius: 12px; }
    hr { border-color: var(--line); }
    @media (max-width: 640px) {
        .block-container { padding: 1.25rem 1rem 3rem; }
        .brand-row { margin-bottom: 1.5rem; }
    }
    </style>
    """.replace(
        "__BACKGROUND_IMAGE__",
        BACKGROUND_IMAGE
        or "radial-gradient(ellipse at 50% -20%, #29473a 0%, #172b23 42%, #101b17 100%)",
    ),
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="brand-row">
      <div class="brand-mark">✦</div>
      <div>
        <div class="brand-name">RuneSmith</div>
        <div class="brand-tagline">A little magic for your next great adventure.</div>
      </div>
    </div>
    <div class="eyebrow">The quest forge</div>
    <h1 class="intro-title">Forge your next adventure</h1>
    <p class="intro-copy">Choose a realm and challenge level to summon a new quest.</p>
    """,
    unsafe_allow_html=True,
)

with st.container(border=True):
    st.markdown('<div class="section-label">Your quest settings</div>', unsafe_allow_html=True)
    realm_col, tier_col = st.columns([1.2, 1], gap="large")
    with realm_col:
        realm = st.selectbox("Realm", REALMS, label_visibility="visible")
    with tier_col:
        tier = st.slider("Challenge tier", min_value=1, max_value=5, value=3)
        st.markdown(
            f'<span class="tier-chip">{TIER_NAMES[tier]} difficulty</span>',
            unsafe_allow_html=True,
        )
    generate_clicked = st.button(
        "✧  Generate quest",
        type="primary",
        use_container_width=True,
    )

if generate_clicked:
    with st.spinner("The ancient scrolls are being written…"):
        try:
            response = requests.post(
                f"{API_URL}/generate-quest",
                json={"realm": realm, "challenge_tier": tier},
                timeout=90,
            )
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict) or not isinstance(payload.get("quest"), dict):
                st.error("RuneSmith returned an unexpected response. Please try again.")
            else:
                st.session_state["current_result"] = payload
        except requests.RequestException as exc:
            detail = "Could not reach RuneSmith API. Check that the FastAPI server is running."
            if getattr(exc, "response", None) is not None:
                try:
                    error_body = exc.response.json()
                    if isinstance(error_body, dict):
                        detail = error_body.get("detail", detail)
                except ValueError:
                    pass
            st.error(detail)
        except ValueError:
            st.error("RuneSmith returned an unreadable response. Please try again.")

result = st.session_state.get("current_result")
if result:
    quest = result["quest"]
    image_data = result.get("image") or {}

    st.markdown('<div class="section-label">A world takes shape</div>', unsafe_allow_html=True)
    if image_data.get("local_url"):
        st.image(f"{API_URL}{image_data['local_url']}", use_container_width=True)
        source_url = image_data.get("source_url", "https://images.google.com/")
        source_name = html.escape(str(image_data.get("source_name", "Google Images result")))
        st.caption(f"Artwork source: {source_name} · [View original]({source_url})")
    else:
        st.info(
            "No usable artwork was returned. Check the FastAPI terminal for SerpAPI "
            "diagnostics (API-key/quota issues or blocked image sources), then try again."
        )

    with st.container(border=True):
        st.markdown(f'<h2 class="quest-title">{html.escape(str(quest["title"]))}</h2>', unsafe_allow_html=True)
        realm_label = html.escape(str(quest["realm"]))
        difficulty_label = html.escape(str(quest["difficulty"]))
        st.markdown(
            f'<div class="quest-meta">{realm_label} &nbsp;·&nbsp; '
            f'Tier {int(quest["challenge_tier"])} &nbsp;·&nbsp; {difficulty_label}</div>',
            unsafe_allow_html=True,
        )
        st.divider()
        st.markdown("#### 📜 The story")
        st.write(quest["story"])

    with st.container(border=True):
        st.markdown("#### 🎯 Your objective")
        st.markdown(f"> {quest['main_objective']}")

    st.markdown("#### 🗺️ Tasks")
    task_columns = st.columns(2, gap="medium")
    for index, task in enumerate(quest.get("tasks", [])):
        with task_columns[index % 2]:
            _render_task(task)

    st.markdown("#### 🧙 Characters")
    character_columns = st.columns(min(2, max(1, len(quest.get("characters", [])))), gap="medium")
    for index, character in enumerate(quest.get("characters", [])):
        with character_columns[index % len(character_columns)]:
            _render_character(character)

    section_columns = st.columns(2, gap="medium")
    entity_sections = [
        ("✨ Magical elements", quest.get("magical_elements", []), "✨"),
        ("⚠️ Challenges", quest.get("challenges", []), "⚠️"),
        ("🏆 Rewards", quest.get("rewards", []), "🏆"),
    ]
    for index, (heading, items, fallback_icon) in enumerate(entity_sections):
        with section_columns[index % 2]:
            st.markdown(f"#### {heading}")
            for item in items:
                _render_entity(item, fallback_icon)

    with st.container(border=True):
        st.markdown("#### 🏁 Quest completion")
        st.write(quest["completion_criteria"])

st.divider()
try:
    history_response = requests.get(f"{API_URL}/last-quests", timeout=5)
    history_response.raise_for_status()
    history_body = history_response.json()
    history = history_body.get("quests", []) if isinstance(history_body, dict) else []
    st.markdown('<div class="section-label">From the chronicles</div>', unsafe_allow_html=True)
    st.subheader(f"Quest history · {min(len(history), 5)} most recent")
    if not history:
        st.caption("Your generated quests will be kept here during this session.")
    else:
        for item in history:
            title = str(item.get("title", "Untitled quest"))
            quest_tier = item.get("challenge_tier", "—")
            with st.expander(f"{title}  ·  Tier {quest_tier}"):
                st.caption(f"{item.get('realm', 'Unknown realm')} · {item.get('difficulty', '')}")
                st.markdown("##### 📜 Story")
                st.write(item.get("story", "No story available."))
                st.markdown("##### 🎯 Objective")
                st.write(item.get("main_objective", ""))
                for task in item.get("tasks", []):
                    _render_task(task)
                for character in item.get("characters", []):
                    _render_character(character)
                for heading, key, fallback_icon in (
                    ("✨ Magical elements", "magical_elements", "✨"),
                    ("⚠️ Challenges", "challenges", "⚠️"),
                    ("🏆 Rewards", "rewards", "🏆"),
                ):
                    entries = item.get(key, [])
                    if entries:
                        st.markdown(f"##### {heading}")
                        for entry in entries:
                            _render_entity(entry, fallback_icon)
                st.markdown("##### 🏁 Completion")
                st.write(item.get("completion_criteria", ""))
except (requests.RequestException, ValueError):
    st.caption("Quest history is unavailable while the API is offline.")
