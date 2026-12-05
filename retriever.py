
from vector_store import store_documents, get_existing_ids
import os
import re
import math

from dotenv import load_dotenv
from openai import OpenAI

# ----------------------------------
# CONFIGURATION
# ----------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

KNOWLEDGE_DIR = os.path.join(BASE_DIR, "knowledge_base")

EMBEDDING_MODEL = "text-embedding-3-small"


# ----------------------------------
# DOCUMENT PROCESSING
# ----------------------------------

def load_document(file_path):
    """Read a knowledge-base document."""

    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def split_into_chunks(content):
    """Split document into topic-based chunks."""

    chunks = re.split(r"(?=TOPIC: )", content)

    return [
        chunk.strip()
        for chunk in chunks
        if chunk.strip()
    ]


def generate_embeddings(text_list):
    """Convert text into numerical vectors."""

    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text_list
    )

    return [item.embedding for item in response.data]


# ----------------------------------
# SEMANTIC SEARCH (LOCAL TESTING)
# ----------------------------------

def cosine_similarity(vector_a, vector_b):
    """Calculate similarity between two vectors."""

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def search_knowledge(question, chunks, chunk_embeddings):
    """Find the most relevant document chunk."""

    question_embedding = generate_embeddings([question])[0]

    results = []

    for chunk, embedding in zip(chunks, chunk_embeddings):

        score = cosine_similarity(
            question_embedding,
            embedding
        )

        results.append((score, chunk))

    results.sort(key=lambda item: item[0], reverse=True)

    return results


# ----------------------------------
# MULTI-DOCUMENT INGESTION
# ----------------------------------

def ingest_knowledge_base():
    """Load and store all knowledge-base text documents."""

    document_files = [
        file_name
        for file_name in os.listdir(KNOWLEDGE_DIR)
        if file_name.endswith(".txt")
    ]

    if not document_files:
        print("No knowledge-base documents found.")
        return

    print(f"Found {len(document_files)} knowledge documents.")

    for file_name in sorted(document_files):

        file_path = os.path.join(KNOWLEDGE_DIR, file_name)

        print(f"\nProcessing: {file_name}")

        # Load and split document
        document = load_document(file_path)
        chunks = split_into_chunks(document)

        print(f"Total chunks: {len(chunks)}")

        # Create a unique ID prefix for each source
        source_name = os.path.splitext(file_name)[0]

        source_id = re.sub(
            r"[^a-zA-Z0-9]+",
            "_",
            source_name
        ).strip("_").lower()

        # Preserve the original IDs from the first ingestion
        if source_id == "fitness_fundamentals":
            source_id = "fitness"

        ids = [
            f"{source_id}_{i}"
            for i in range(len(chunks))
        ]

        # Check which chunks already exist
        existing_ids = get_existing_ids(ids)

        new_chunks = []
        new_ids = []

        for chunk, chunk_id in zip(chunks, ids):

            if chunk_id not in existing_ids:
                new_chunks.append(chunk)
                new_ids.append(chunk_id)

        if not new_chunks:
            print("All chunks already exist. Skipping.")
            continue

        # Generate embeddings only for new chunks
        print(f"Generating {len(new_chunks)} new embeddings...")

        new_embeddings = generate_embeddings(new_chunks)

        # Store new documents
        store_documents(
            new_chunks,
            new_embeddings,
            ids=new_ids,
            source=file_name
        )

        print(f"Successfully processed: {file_name}")


# ----------------------------------
# MAIN EXECUTION
# ----------------------------------

if __name__ == "__main__":

    ingest_knowledge_base()

    print("\nKnowledge-base ingestion completed.")
