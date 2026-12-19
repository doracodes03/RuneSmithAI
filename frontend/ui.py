"""Streamlit user interface for RuneSmith."""
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="RuneSmith | Quest Generator",
    page_icon="🧙",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp { background: linear-gradient(135deg, #101827 0%, #1d2638 55%, #251c36 100%); }
    h1, h2, h3, p, label { color: #f2eee7; }
    .quest-panel { background: rgba(255,255,255,.07); padding: 1.2rem;
                   border: 1px solid rgba(255,255,255,.14); border-radius: 14px; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧙 RuneSmith")
st.caption("Turn a realm and a challenge into your next legendary adventure.")

realms = [
    "Enchanted Forest",
    "Ancient Ruins",
    "Frozen Wasteland",
    "Crystal Desert",
    "Underwater Kingdom",
    "Shadow Realm",
    "Floating Islands",
    "Dragon Citadel",
]

left, right = st.columns([1, 1])
with left:
    realm = st.selectbox("Choose your realm", realms)
with right:
    tier = st.slider("Challenge tier", min_value=1, max_value=5, value=3)

tier_names = {
    1: "Beginner", 2: "Easy", 3: "Intermediate", 4: "Hard", 5: "Expert"
}
st.caption(f"Selected difficulty: **{tier_names[tier]}**")

if st.button("✨ Generate my quest", type="primary", use_container_width=True):
    with st.spinner("The ancient scrolls are being written..."):
        try:
            response = requests.post(
                f"{API_URL}/generate-quest",
                json={"realm": realm, "challenge_tier": tier},
                timeout=90,
            )
            response.raise_for_status()
            st.session_state["current_result"] = response.json()
        except requests.RequestException as exc:
            detail = "Could not reach RuneSmith API. Start the FastAPI server first."
            if getattr(exc, "response", None) is not None:
                try:
                    detail = exc.response.json().get("detail", detail)
                except ValueError:
                    pass
            st.error(detail)

result = st.session_state.get("current_result")
if result:
    quest = result["quest"]
    st.divider()
    st.markdown(f"## {quest['title']}")
    st.caption(f"{quest['realm']} · Tier {quest['challenge_tier']} · {quest['difficulty']}")

    image_data = result.get("image")
    if image_data and image_data.get("local_url"):
        st.image(f"{API_URL}{image_data['local_url']}", use_container_width=True)
        st.caption(
            f"Image: {image_data.get('photographer', 'Pixabay contributor')} · "
            f"[View on Pixabay]({image_data.get('source_url', 'https://pixabay.com/')})"
        )

    st.markdown("### The story")
    st.write(quest["story"])
    st.markdown("### Main objective")
    st.write(quest["main_objective"])

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Tasks")
        for task in quest["tasks"]:
            st.markdown(f"- {task}")
        st.markdown("### Characters")
        for character in quest["characters"]:
            st.markdown(f"- {character}")
        st.markdown("### Challenges")
        for challenge in quest["challenges"]:
            st.markdown(f"- {challenge}")
    with col2:
        st.markdown("### Magical elements")
        for element in quest["magical_elements"]:
            st.markdown(f"- {element}")
        st.markdown("### Rewards")
        for reward in quest["rewards"]:
            st.markdown(f"- {reward}")
        st.markdown("### Completion criteria")
        st.write(quest["completion_criteria"])

with st.expander("📜 Recent quests"):
    try:
        history_response = requests.get(f"{API_URL}/last-quests", timeout=5)
        history_response.raise_for_status()
        history = history_response.json().get("quests", [])
        if not history:
            st.caption("No quests generated in this session yet.")
        for item in history:
            with st.expander(f"{item['title']} · Tier {item['challenge_tier']}"):
                st.write(item["story"])
    except requests.RequestException:
        st.caption("History will appear when the API is running.")
