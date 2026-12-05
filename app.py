import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError
from vector_store import search_documents

# Load API key
load_dotenv(
    dotenv_path=os.path.join(os.path.dirname(__file__), ".env")
)

# Page configuration
st.set_page_config(
    page_title="AI Fitness Assistant",
    page_icon="💪",
    layout="centered"
)

st.title("💪 AI Fitness Assistant")
st.write("Your personalised AI-powered fitness companion.")

# Check API key
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    st.error("API key not found. Please check your .env file.")
    st.stop()

client = OpenAI(api_key=api_key)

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

st.sidebar.title("🏋️ Fitness Profile")
st.sidebar.write("Tell your assistant about your goals.")

goal = st.sidebar.selectbox(
    "Your fitness goal",
    [
        "Build muscle",
        "Lose weight",
        "Gain Weight",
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

if st.sidebar.button("Clear conversation"):
    st.session_state.messages = []
    st.rerun()

# Display conversation history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ----------------------------------
# CHAT INPUT
# ----------------------------------

user_input = st.chat_input("Ask your fitness question...")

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
                    max_output_tokens=600
                )

                ai_response = response.output_text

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
