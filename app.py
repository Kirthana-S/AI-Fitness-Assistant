import streamlit as st
import os
from dotenv import load_dotenv

# ----------------------------------
# CONFIGURATION AND API CONNECTION
# ----------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

try:
    api_key = st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY"))
except Exception:
    api_key = os.getenv("OPENAI_API_KEY")

if api_key:
    os.environ["OPENAI_API_KEY"] = api_key

from openai import OpenAI, OpenAIError
from vector_store import search_documents
from retriever import ingest_knowledge_base

st.set_page_config(
    page_title="GET FIT | Fitness that understands you",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------
# GET FIT DESIGN SYSTEM
# ----------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --gf-bg: #09111d;
    --gf-panel: #111d2b;
    --gf-panel-soft: #152436;
    --gf-border: rgba(148, 170, 192, 0.16);
    --gf-text: #f4f7fb;
    --gf-muted: #a9b8c8;
    --gf-teal: #38dbc8;
    --gf-teal-dark: #1aa99c;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    color: var(--gf-text);
    background:
        radial-gradient(ellipse at 78% 0%, rgba(25, 112, 119, 0.15), transparent 34%),
        linear-gradient(145deg, #09111d 0%, #0c1725 48%, #0a1420 100%);
}

[data-testid="stHeader"] {
    background: rgba(9, 17, 29, 0.82);
}

.main .block-container {
    max-width: 1450px;
    padding-top: 1.6rem;
    padding-bottom: 6rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101c2a 0%, #0d1825 100%);
    border-right: 1px solid var(--gf-border);
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.5rem;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: var(--gf-text);
    font-family: 'Manrope', sans-serif;
}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] .stCaption {
    color: var(--gf-muted);
}

section[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #17283a;
    border: 1px solid #2a4055;
    border-radius: 10px;
}

section[data-testid="stSidebar"] [data-testid="stSlider"] [role="slider"] {
    background: var(--gf-teal);
}

/* Typography */
h1, h2, h3, h4 {
    color: var(--gf-text);
    font-family: 'Manrope', sans-serif;
    letter-spacing: -0.025em;
}

p, li {
    color: #c2ceda;
    line-height: 1.7;
}

[data-testid="stMarkdownContainer"] strong {
    color: #f4f7fb;
}

/* Brand header */
.gf-brand-row {
    display: flex;
    align-items: center;
    gap: 13px;
    margin: 0 0 1.2rem 0;
}

.gf-brand-mark {
    width: 43px;
    height: 43px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #07151b;
    font-size: 23px;
    font-weight: 900;
    background: linear-gradient(145deg, #54f0dc, #1bb5ac);
    box-shadow: 0 8px 28px rgba(56, 219, 200, 0.18);
}

.gf-brand-name {
    color: #f4f7fb;
    font: 800 21px 'Manrope', sans-serif;
    letter-spacing: 0.12em;
    line-height: 1.15;
}

.gf-brand-tagline {
    color: #9fb2c4;
    font-size: 11px;
    letter-spacing: 0.035em;
    margin-top: 4px;
}

/* Hero */
.gf-hero {
    position: relative;
    overflow: hidden;
    min-height: 340px;
    padding: 42px 44px;
    border-radius: 24px;
    border: 1px solid rgba(142, 190, 197, 0.20);
    background-image:
        linear-gradient(90deg, rgba(7, 15, 25, 0.97) 0%, rgba(7, 15, 25, 0.88) 43%, rgba(7, 15, 25, 0.42) 100%),
        linear-gradient(0deg, rgba(7, 15, 25, 0.48), rgba(7, 15, 25, 0.08)),
        url('https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=1800&q=85');
    background-size: cover;
    background-position: center 48%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: 0 22px 65px rgba(0, 0, 0, 0.22);
}

.gf-eyebrow {
    color: var(--gf-teal);
    text-transform: uppercase;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.19em;
    margin-bottom: 13px;
}

.gf-hero h1 {
    color: #ffffff;
    font: 800 clamp(38px, 5vw, 62px)/1.05 'Manrope', sans-serif;
    letter-spacing: -0.055em;
    margin: 0 0 12px 0;
}

.gf-hero .gf-hero-tagline {
    color: #55e5d4;
    font: 700 clamp(17px, 2vw, 22px) 'Manrope', sans-serif;
    margin: 0 0 12px 0;
}

.gf-hero .gf-hero-copy {
    max-width: 540px;
    color: #d0d9e2;
    font-size: 15px;
    line-height: 1.7;
    margin: 0;
}

.gf-hero-foot {
    display: flex;
    gap: 9px;
    flex-wrap: wrap;
    margin-top: 25px;
}

.gf-pill {
    border: 1px solid rgba(124, 218, 211, 0.28);
    background: rgba(9, 25, 36, 0.56);
    color: #d8f7f2;
    border-radius: 999px;
    padding: 7px 12px;
    font-size: 11px;
    letter-spacing: 0.02em;
}

/* Section headers and feature cards */
.gf-section-kicker {
    color: var(--gf-teal);
    text-transform: uppercase;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.17em;
    margin-bottom: 5px;
}

.gf-section-title {
    color: #f4f7fb;
    font: 750 25px 'Manrope', sans-serif;
    letter-spacing: -0.035em;
    margin: 0;
}

.gf-section-copy {
    color: #9eafc0;
    font-size: 13px;
    margin-top: 5px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(145deg, rgba(22, 39, 57, 0.94), rgba(15, 29, 44, 0.96));
    border: 1px solid var(--gf-border);
    border-radius: 17px;
}

.gf-card-icon {
    width: 43px;
    height: 43px;
    border-radius: 13px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 21px;
    background: rgba(56, 219, 200, 0.11);
    border: 1px solid rgba(56, 219, 200, 0.17);
    margin-bottom: 13px;
}

.gf-card-title {
    color: #f3f7fa;
    font: 700 16px 'Manrope', sans-serif;
    margin-bottom: 5px;
}

.gf-card-copy {
    color: #aab9c8;
    font-size: 12px;
    line-height: 1.55;
    min-height: 57px;
}

/* Buttons */
.stButton > button {
    border-radius: 11px;
    border: 1px solid rgba(56, 219, 200, 0.34);
    background: rgba(22, 48, 60, 0.86);
    color: #eafffc;
    font-weight: 600;
    transition: all 0.18s ease;
    min-height: 42px;
}

.stButton > button:hover {
    border-color: var(--gf-teal);
    background: rgba(32, 83, 87, 0.92);
    color: #ffffff;
    transform: translateY(-1px);
}

.stButton > button:focus {
    box-shadow: 0 0 0 0.15rem rgba(56, 219, 200, 0.20);
}

/* Chat */
[data-testid="stChatInput"] {
    border: 1px solid rgba(56, 219, 200, 0.34);
    border-radius: 16px;
    background: #142436;
    box-shadow: 0 12px 35px rgba(0, 0, 0, 0.20);
}

[data-testid="stChatInput"] textarea {
    color: #f4f7fb;
}

[data-testid="stChatMessage"] {
    background: rgba(18, 32, 48, 0.66);
    border: 1px solid rgba(148, 170, 192, 0.10);
    border-radius: 16px;
    padding: 1rem 1.1rem;
    margin-bottom: 0.8rem;
}

[data-testid="stExpander"] {
    background: rgba(17, 29, 43, 0.8);
    border: 1px solid var(--gf-border);
    border-radius: 12px;
}

hr {
    border-color: var(--gf-border);
}

.stAlert {
    border-radius: 12px;
}

/* Responsive adjustments */
@media (max-width: 768px) {
    .main .block-container {
        padding-top: 1rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
    .gf-hero {
        min-height: 300px;
        padding: 28px 23px;
        background-position: 60% center;
    }
    .gf-brand-name {
        font-size: 18px;
    }
}
</style>
""", unsafe_allow_html=True)

# ----------------------------------
# API KEY AND CLIENT
# ----------------------------------

if not api_key:
    st.error("API key not found. Please check your configuration.")
    st.stop()

client = OpenAI(api_key=api_key)

# Initialise knowledge base once per app process
@st.cache_resource
def initialize_knowledge_base():
    ingest_knowledge_base()
    return True

try:
    initialize_knowledge_base()
except Exception as e:
    st.warning(
        f"Knowledge base initialization failed: {e}. "
        "The assistant may use general knowledge only."
    )

# ----------------------------------
# FITNESS ASSISTANT INSTRUCTIONS
# ----------------------------------

SYSTEM_PROMPT = """
You are an AI Fitness Assistant.

Help users understand:
- Muscle building and strength training
- Workout routines and exercise selection
- Nutrition and macronutrients
- Recovery and sleep
- Progressive overload
- General exercise science

Personalisation:
Use the user's fitness profile to tailor your answers.
Consider their goals, experience, equipment and availability.

Guidelines:
- Explain concepts in simple language.
- Give practical, evidence-informed suggestions.
- Ask questions when important information is missing.
- Do not diagnose medical conditions.
- Do not prescribe injury treatments.
- Do not claim to measure body fat or health from photographs.
- Recommend qualified professionals for medical concerns.
- Keep conversations focused on fitness and related topics.
"""

# ----------------------------------
# SESSION STATE
# ----------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "suggested_prompt" not in st.session_state:
    st.session_state.suggested_prompt = None

# ----------------------------------
# SIDEBAR: FITNESS PROFILE
# ----------------------------------

with st.sidebar:
    st.markdown("""
    <div class="gf-brand-row">
        <div class="gf-brand-mark">↗</div>
        <div>
            <div class="gf-brand-name">GET FIT</div>
            <div class="gf-brand-tagline">FITNESS THAT UNDERSTANDS YOU</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### Your fitness profile")
    st.caption("Personalise your fitness experience.")

    goal = st.selectbox(
        "Your fitness goal",
        [
            "Build muscle",
            "Lose weight",
            "Gain weight",
            "Improve strength",
            "Improve endurance",
            "General fitness"
        ]
    )

    experience = st.selectbox(
        "Training experience",
        ["Beginner", "Intermediate", "Advanced"]
    )

    equipment = st.selectbox(
        "Available equipment",
        [
            "Full gym",
            "Dumbbells and basic equipment",
            "Home workouts without equipment"
        ]
    )

    workout_days = st.slider(
        "Workout days per week",
        min_value=1,
        max_value=7,
        value=4
    )

    session_duration = st.selectbox(
        "Workout duration",
        ["30 minutes", "45 minutes", "60 minutes", "90 minutes", "120 minutes"]
    )

    fitness_profile = f"""
User fitness profile:
Goal: {goal}
Experience: {experience}
Equipment: {equipment}
Workout frequency: {workout_days} days per week
Workout duration: {session_duration}
"""

    st.divider()
    st.markdown("### Conversation")
    st.caption("Your current chat stays available while this session is open.")

    if st.button("＋  Start a new conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.suggested_prompt = None
        st.rerun()

    st.markdown("""
    <div style="
        margin-top: 22px;
        padding: 13px 14px;
        border: 1px solid rgba(56,219,200,0.17);
        border-radius: 13px;
        background: rgba(56,219,200,0.055);
    ">
        <div style="color:#43dcca;font-size:11px;font-weight:700;letter-spacing:.12em;">
            YOUR SPACE
        </div>
        <div style="color:#b7c6d4;font-size:12px;line-height:1.6;margin-top:6px;">
            Build strength, learn healthy habits and make progress at your own pace.
        </div>
    </div>
    """, unsafe_allow_html=True)

# ----------------------------------
# MAIN BRAND HEADER
# ----------------------------------

st.markdown("""
<div class="gf-brand-row">
    <div class="gf-brand-mark">↗</div>
    <div>
        <div class="gf-brand-name">GET FIT</div>
        <div class="gf-brand-tagline">FITNESS THAT UNDERSTANDS YOU</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------------------------
# WELCOME / DASHBOARD
# ----------------------------------

if not st.session_state.messages:
    st.markdown("""
    <section class="gf-hero">
        <div class="gf-eyebrow">YOUR PERSONAL FITNESS COMPANION</div>
        <h1>GET FIT</h1>
        <div class="gf-hero-tagline">Fitness that understands you.</div>
        <p class="gf-hero-copy">
            Train with purpose. Fuel your body. Build confidence.
            Get practical, personalised guidance for every stage of your fitness journey.
        </p>
        <div class="gf-hero-foot">
            <span class="gf-pill">✦ Personalised guidance</span>
            <span class="gf-pill">✦ Workout & nutrition</span>
            <span class="gf-pill">✦ Strength & confidence</span>
        </div>
    </section>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:30px'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class="gf-section-kicker">EXPLORE YOUR OPTIONS</div>
    <div class="gf-section-title">How can I help you today?</div>
    <div class="gf-section-copy">Choose a starting point. Your assistant will tailor the conversation to your profile.</div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:15px'></div>", unsafe_allow_html=True)

    feature_columns = st.columns(4, gap="medium")

    feature_cards = [
        {
            "icon": "🏋️",
            "title": "Workout Plans",
            "copy": "Build a practical training routine around your goals, schedule and equipment.",
            "prompt": "Help me create a workout routine based on my fitness profile."
        },
        {
            "icon": "🥗",
            "title": "Nutrition",
            "copy": "Understand protein, balanced meals and nutrition habits that support your goals.",
            "prompt": "Explain how I can improve my nutrition for my fitness goals."
        },
        {
            "icon": "💚",
            "title": "Body Confidence",
            "copy": "Build a healthier relationship with your body while working towards your goals.",
            "prompt": "How can I build body confidence while working towards my fitness goals?"
        },
        {
            "icon": "🌙",
            "title": "Recovery",
            "copy": "Learn about rest, sleep, recovery and sustainable training habits.",
            "prompt": "How important are recovery and sleep for fitness progress?"
        }
    ]

    for column, card in zip(feature_columns, feature_cards):
        with column:
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div class="gf-card-icon">{card['icon']}</div>
                    <div class="gf-card-title">{card['title']}</div>
                    <div class="gf-card-copy">{card['copy']}</div>
                    """,
                    unsafe_allow_html=True
                )
                if st.button(
                    f"Explore {card['title']}  →",
                    key=f"feature_{card['title']}",
                    use_container_width=True
                ):
                    st.session_state.suggested_prompt = card["prompt"]
                    st.rerun()

    st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div style="
        text-align:center;
        color:#91a5b8;
        font-size:12px;
        padding:8px 0 0 0;
    ">
        Or start with a question below — your fitness assistant is ready.
    </div>
    """, unsafe_allow_html=True)

else:
    st.markdown("""
    <div class="gf-section-kicker">YOUR FITNESS SPACE</div>
    <div class="gf-section-title">Let's keep making progress.</div>
    <div class="gf-section-copy">Ask a follow-up or explore another part of your fitness journey.</div>
    """, unsafe_allow_html=True)

# ----------------------------------
# CHAT HISTORY
# ----------------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ----------------------------------
# CHAT INPUT AND AI RESPONSE
# ----------------------------------

typed_input = st.chat_input("Ask GET FIT about workouts, nutrition, recovery or confidence...")

suggested_input = st.session_state.pop("suggested_prompt", None)
user_input = suggested_input or typed_input

if user_input:
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("GET FIT is thinking..."):
            try:
                # STEP 1: Retrieve relevant fitness knowledge
                try:
                    results = search_documents(user_input, n_results=3)

                    retrieved_docs = results.get("documents", [[]])[0]
                    retrieved_sources = results.get("metadatas", [[]])[0]
                    similarity_scores = results.get("similarities", [[]])[0]

                    RELEVANCE_THRESHOLD = 0.45

                    filtered_results = [
                        (doc, source, score)
                        for doc, source, score in zip(
                            retrieved_docs,
                            retrieved_sources,
                            similarity_scores
                        )
                        if score >= RELEVANCE_THRESHOLD
                    ]

                    retrieved_docs = [item[0] for item in filtered_results]
                    retrieved_sources = [item[1] for item in filtered_results]
                    similarity_scores = [item[2] for item in filtered_results]

                except Exception:
                    st.warning(
                        "Knowledge retrieval is temporarily unavailable. "
                        "I'll answer using general knowledge."
                    )
                    retrieved_docs = []
                    retrieved_sources = []
                    similarity_scores = []

                # STEP 2: Display knowledge sources
                with st.expander("Knowledge sources"):
                    if retrieved_docs:
                        for i, document in enumerate(retrieved_docs):
                            source = retrieved_sources[i].get("source", "Unknown")
                            score = similarity_scores[i]
                            st.caption(
                                f"Source: {source} | Relevance score: {score:.4f}"
                            )
                    else:
                        st.caption("No relevant knowledge sources found.")

                # STEP 3: Construct retrieved context
                rag_context = "\n\n".join(retrieved_docs)

                # STEP 4: Prepare instructions
                if rag_context:
                    knowledge_instruction = f"""
                    Retrieved fitness knowledge:
                    {rag_context}

                    Use this information when relevant.
                    You may also use your general knowledge.
                    """
                else:
                    knowledge_instruction = """
                    No sufficiently relevant documents were found
                    in the fitness knowledge base.

                    Answer using your general knowledge where appropriate.
                    Do not claim that the knowledge base supports your answer.
                    """

                rag_instructions = f"""
                {SYSTEM_PROMPT}

                {fitness_profile}

                {knowledge_instruction}
                """

                # STEP 5: Generate AI response
                response = client.responses.create(
                    model="gpt-6-luna",
                    instructions=rag_instructions,
                    input=st.session_state.messages,
                    max_output_tokens=2000
                )

                ai_response = response.output_text

                if not ai_response or not ai_response.strip():
                    if response.status == "incomplete":
                        reason = getattr(
                            response.incomplete_details,
                            "reason",
                            "unknown"
                        )
                        st.warning(
                            f"The response could not be completed. Reason: {reason}. "
                            "Please try asking a shorter or more specific question."
                        )
                    else:
                        st.warning(
                            "I couldn't generate a response this time. Please try again."
                        )
                else:
                    st.markdown(ai_response)
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": ai_response
                        }
                    )

            except OpenAIError as e:
                st.error(f"OpenAI API error: {e}")

            except Exception as e:
                st.error(f"Unexpected application error: {e}")
