
import streamlit as st
import os
from dotenv import load_dotenv

# Load local environment variables
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

# Read API key from Streamlit Cloud or local environment
try:
    api_key = st.secrets.get(
        "OPENAI_API_KEY",
        os.getenv("OPENAI_API_KEY")
    )
except Exception:
    api_key = os.getenv("OPENAI_API_KEY")

# Make API key available to other Python modules
if api_key:
    os.environ["OPENAI_API_KEY"] = api_key

from openai import OpenAI, OpenAIError
from vector_store import search_documents
from retriever import ingest_knowledge_base

# Page configuration
st.set_page_config(
    page_title="AI Fitness Assistant",
    page_icon="💪",
    layout="centered"
)


# ----------------------------------
# CUSTOM UI STYLING
# ----------------------------------

st.markdown("""
<style>

/* Main application background */
.stApp {
    background-color: #141619;
}

/* Sidebar background */
section[data-testid="stSidebar"] {
    background-color: #1C2024;
    border-right: 1px solid #30363D;
}

/* Main heading */
h1 {
    color: #E8EDF2;
    font-weight: 700;
}

/* Section headings */
h2, h3 {
    color: #CDB4DB;
}

/* General text */
.stMarkdown p {
    line-height: 1.7;
}

/* Buttons */
.stButton > button {
    border-radius: 10px;
    border: 1px solid #A8DADC;
    transition: 0.2s ease;
}

.stButton > button:hover {
    border-color: #CDB4DB;
    color: #CDB4DB;
}

/* Chat input */
[data-testid="stChatInput"] {
    border: 1px solid #52676A;
    border-radius: 12px;
}

/* Expanders */
[data-testid="stExpander"] {
    border: 1px solid #343B40;
    border-radius: 10px;
}

/* Slider accent */
.stSlider [data-baseweb="slider"] div[role="slider"] {
    background-color: #A8DADC;
}

/* Subtle separators */
hr {
    border-color: #343B40;
}

</style>
""", unsafe_allow_html=True)


st.title("💪 AI Fitness Assistant")

st.markdown(
    """
    <p style="
        color: #A8DADC;
        font-size: 17px;
        margin-top: -10px;
    ">
        Your personalised AI-powered fitness companion.
    </p>
    """,
    unsafe_allow_html=True
)

st.divider()


# Check API key
try:
    api_key = st.secrets.get(
        "OPENAI_API_KEY",
        os.getenv("OPENAI_API_KEY")
    )
except Exception:
    api_key = os.getenv("OPENAI_API_KEY")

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


# Fitness assistant instructions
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
# FITNESS PROFILE
# ----------------------------------


st.sidebar.markdown(
    """
    <div style="padding: 8px 0 14px 0;">
        <h3 style="color: #A8DADC; margin-bottom: 5px;">
            🏋️ Fitness Profile
        </h3>
        <p style="color: #AEB8C2; font-size: 13px;">
            Personalise your fitness experience.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.divider()


goal = st.sidebar.selectbox(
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

experience = st.sidebar.selectbox(
    "Training experience",
    [
        "Beginner",
        "Intermediate",
        "Advanced"
    ]
)

equipment = st.sidebar.selectbox(
    "Available equipment",
    [
        "Full gym",
        "Dumbbells and basic equipment",
        "Home workouts without equipment"
    ]
)

workout_days = st.sidebar.slider(
    "Workout days per week",
    min_value=1,
    max_value=7,
    value=4
)

session_duration = st.sidebar.selectbox(
    "Workout duration",
    [
        "30 minutes",
        "45 minutes",
        "60 minutes",
        "90 minutes",
        "120 minutes"
    ]
)

# Create profile context
fitness_profile = f"""
User fitness profile:
Goal: {goal}
Experience: {experience}
Equipment: {equipment}
Workout frequency: {workout_days} days per week
Workout duration: {session_duration}
"""

# ----------------------------------
# CONVERSATION MANAGEMENT
# ----------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []
    
st.sidebar.divider()
st.sidebar.caption("Conversation settings")
if st.sidebar.button("Clear conversation"):
    st.session_state.messages = []
    st.rerun()


# ----------------------------------
# WELCOME SCREEN
# ----------------------------------

if not st.session_state.messages:

    with st.container(border=True):

        st.markdown(
            """
            <div style="text-align: center; padding: 12px 5px;">
                <div style="font-size: 38px;">🌿</div>
                <h3 style="color: #A8DADC;">
                    Welcome to your fitness journey!
                </h3>
                <p style="color: #B8C0C8;">
                    Ask me about workouts, nutrition, recovery
                    or building a positive relationship with your body.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("##### ✨ Explore what I can help you with")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("💪 Workout planning", use_container_width=True):
                st.session_state.suggested_prompt = (
                    "Help me create a workout routine based on my fitness profile."
                )
                st.rerun()

            if st.button("💗 Body confidence", use_container_width=True):
                st.session_state.suggested_prompt = (
                    "How can I build body confidence while working towards my fitness goals?"
                )
                st.rerun()

        with col2:
            if st.button("🥗 Nutrition guidance", use_container_width=True):
                st.session_state.suggested_prompt = (
                    "Explain how I can improve my nutrition for my fitness goals."
                )
                st.rerun()

            if st.button("😴 Recovery & sleep", use_container_width=True):
                st.session_state.suggested_prompt = (
                    "How important are recovery and sleep for fitness progress?"
                )
                st.rerun()

# Display conversation history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ----------------------------------
# CHAT INPUT
# ----------------------------------


typed_input = st.chat_input("Ask your fitness question...")

suggested_input = st.session_state.pop("suggested_prompt", None)

user_input = suggested_input or typed_input


if user_input:

    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            
            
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

                except Exception as retrieval_error:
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
                            source = retrieved_sources[i].get(
                                "source", "Unknown"
                            )
                            score = similarity_scores[i]

                            st.caption(
                                f"Source: {source} | "
                                f"Relevance score: {score:.4f}"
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

                # Extract AI response
                ai_response = response.output_text

                # Check whether the API returned a complete text response
                if not ai_response or not ai_response.strip():

                    if response.status == "incomplete":
                        reason = getattr(response.incomplete_details, "reason", "unknown")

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

