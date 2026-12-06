
import chromadb
from openai import OpenAI
from dotenv import load_dotenv
import os

# Project directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load local environment variables
load_dotenv(os.path.join(BASE_DIR, ".env"))

# OpenAI client
client_ai = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Persistent database location
DB_PATH = os.path.join(BASE_DIR, "chroma_db")

client = chromadb.PersistentClient(path=DB_PATH)

# Create or retrieve collection
collection = client.get_or_create_collection(
    name="fitness_knowledge"
)



def get_existing_ids(ids):
    """Return IDs that already exist in ChromaDB."""

    results = collection.get(ids=ids)

    return set(results["ids"])


def store_documents(chunks, embeddings, ids, source):
    """Store document chunks with unique IDs and source metadata."""

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=[
            {"source": source}
            for _ in chunks
        ]
    )

    print(f"Stored documents from: {source}")
    print("Total documents in collection:", collection.count())

EMBEDDING_MODEL = "text-embedding-3-small"


def search_documents(question, n_results=3):

    # Generate embedding for the user's question
    response = client_ai.embeddings.create(
        model=EMBEDDING_MODEL,
        input=question
    )

    question_embedding = response.data[0].embedding

    # Search ChromaDB
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=n_results
    )

    # Calculate similarity from ChromaDB distances
    distances = results.get("distances", [[]])[0]

    similarities = [
        1 / (1 + distance)
        for distance in distances
    ]

    results["similarities"] = [similarities]

    return results




if __name__ == "__main__":

    print("ChromaDB connected successfully!")
    print("Collection:", collection.name)
    print("Stored documents:", collection.count())

    question = "How can I increase the difficulty of my workouts?"

    print("\nSearching for:", question)

    results = search_documents(question, n_results=3)

    print("\nRelevant knowledge:")

    for i, document in enumerate(results["documents"][0]):
        print(f"\nResult {i + 1}:")
        print(document)
