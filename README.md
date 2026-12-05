
# 💪 AI Fitness Assistant

### Your Personalised AI-Powered Fitness Companion

An AI-powered fitness assistant built using Python, OpenAI and Retrieval-Augmented Generation (RAG). The application combines an LLM's general knowledge with a custom fitness knowledge base to provide personalised fitness guidance.

---

> **Project Status:** Version 1 – Development completed locally; deployment preparation in progress.

## 🎯 Project Overview

The AI Fitness Assistant is designed to help users understand and work towards their fitness goals through conversational AI.

Unlike a basic chatbot, this application uses a custom knowledge base and semantic search to retrieve relevant fitness information and provide context-aware responses.

The assistant also incorporates user profiling and body-confidence guidance to support both physical fitness and a positive fitness mindset.

## ✨ Key Features


## 📸 Application Preview

### Home Screen

![AI Fitness Assistant Home Screen](screenshots/homescreen.png)

### AI Conversation

![AI Fitness Assistant AI Convo](screenshots/chat_example.png)


- **AI-powered conversations:** Ask fitness-related questions using natural language.
- **Personalised fitness guidance:** Tailor responses using fitness goals, experience, available equipment and workout availability.
- **Retrieval-Augmented Generation:** Retrieve relevant information from a custom fitness knowledge base before generating responses.
- **Semantic search:** Find relevant content using embeddings and vector similarity.
- **Persistent vector storage:** Store and retrieve knowledge using ChromaDB.
- **Body confidence support:** Provide supportive guidance around body image, self-confidence and positive fitness habits.
- **General knowledge support:** Answer appropriate questions using the LLM's general knowledge when relevant knowledge-base content is unavailable.
- **Retrieval fallback:** Continue conversations when knowledge retrieval is temporarily unavailable.

## 🧠 AI Architecture

The application follows a Retrieval-Augmented Generation workflow.

```text
             User Question
                   |
                   v
          Generate Query Embedding
                   |
                   v
          Search ChromaDB
                   |
                   v
          Retrieve Relevant Documents
                   |
                   v
          Apply Relevance Threshold
                   |
                   v
        Combine Retrieved Context
        + Fitness Profile
        + Conversation History
                   |
                   v
             OpenAI LLM
                   |
                   v
          Generate AI Response
                   |
                   v
             Streamlit UI
```

When no sufficiently relevant documents are found, the assistant can use general LLM knowledge instead of relying on irrelevant retrieved content.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive user interface |
| OpenAI API | AI response generation |
| OpenAI Embeddings | Convert text into vector representations |
| ChromaDB | Persistent vector database |
| Python-dotenv | Environment variable management |

## 📚 Knowledge Base

The application currently uses two knowledge documents:

| Knowledge document | Coverage |
|---|---|
| `fitness_fundamentals.txt` | Progressive overload, strength training, recovery, protein and muscle |
| `body_confidence.txt` | Body respect, fitness confidence, self-talk, comparison and mental wellbeing |

Documents are split into topic-based chunks, converted into embeddings and stored in ChromaDB.

## 📁 Project Structure

```text
AI-Fitness-Assistant/
│
├── app.py
├── retriever.py
├── vector_store.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── knowledge_base/
│   ├── fitness_fundamentals.txt
│   └── body_confidence.txt
│
├── chroma_db/             # Local persistent database
│
└── docs/
    ├── learning/
    └── sprints/
```

The virtual environment, `.env` file and local ChromaDB data are excluded from Git.

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Kirthana-S/AI-Fitness-Assistant/tree/main
cd AI-Fitness-Assistant
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

Activate it on macOS/Linux:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the OpenAI API key

Create a `.env` file in the project root.

Add:

```text
OPENAI_API_KEY=your_openai_api_key
```

Never commit your actual API key.

### 5. Build the knowledge base

Run:

```bash
python retriever.py
```

This processes the knowledge documents, generates embeddings for new chunks and stores them in ChromaDB.

### 6. Launch the application

```bash
streamlit run app.py
```

Open the local Streamlit URL displayed in your terminal.

## 🔍 Key AI Concepts Implemented

This project provides practical experience with:

- Large Language Models (LLMs)
- Prompt engineering and system instructions
- Text embeddings
- Semantic search
- Vector databases
- Retrieval-Augmented Generation (RAG)
- Relevance filtering
- Context augmentation
- Conversation history
- Personalisation through user profiles
- Error handling and fallback mechanisms

## 📖 Project Documentation

The `docs/` directory contains sprint summaries and learning notes documenting the development process, implementation decisions and AI concepts explored.

## 🗺️ Development Roadmap

### Version 1
- [x] Basic conversational AI
- [x] OpenAI API integration
- [x] User profile personalisation
- [x] Knowledge-base processing
- [x] Embedding generation
- [x] ChromaDB integration
- [x] RAG implementation
- [x] Retrieval evaluation and relevance filtering
- [x] Body-confidence knowledge integration
- [x] UI improvements and error handling

### Future Enhancements
- Deployment and public access
- Advanced retrieval and evaluation
- Expanded fitness knowledge base
- Additional AI capabilities

---

**Built as a hands-on AI engineering portfolio project.**
