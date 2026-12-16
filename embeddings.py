import requests

OLLAMA_EMBED_URL = "http://localhost:11434/api/embed"

EMBED_MODEL = "nomic-embed-text:latest"


def generate_embedding(text):

    payload = {
        "model": EMBED_MODEL,
        "input": text
    }

    response = requests.post(
        OLLAMA_EMBED_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    result = response.json()

    return result["embeddings"][0]


import math


def cosine_similarity(vector_a, vector_b):

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    magnitude_a = math.sqrt(sum(a * a for a in vector_a))
    magnitude_b = math.sqrt(sum(b * b for b in vector_b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


import sqlite3
import json

DB_NAME = "memory.db"


def initialize_embedding_table():

    connection = sqlite3.connect(DB_NAME)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS personal_memory_embeddings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fact_id INTEGER NOT NULL UNIQUE,
            embedding TEXT NOT NULL,
            FOREIGN KEY (fact_id) REFERENCES personal_facts(id)
        )
    """)

    connection.commit()
    connection.close()


def save_fact_embedding(fact_id, fact):

    embedding = generate_embedding(fact)

    connection = sqlite3.connect(DB_NAME)

    connection.execute("""
        INSERT OR REPLACE INTO personal_memory_embeddings
        (fact_id, embedding)
        VALUES (?, ?)
    """, (fact_id, json.dumps(embedding)))

    connection.commit()
    connection.close()

    print("Fact embedding saved successfully!")


def search_semantic_memory(query, limit=3):

    query_embedding = generate_embedding(query)

    connection = sqlite3.connect(DB_NAME)

    rows = connection.execute("""
        SELECT
            personal_facts.id,
            personal_facts.category,
            personal_facts.fact,
            personal_memory_embeddings.embedding
        FROM personal_facts
        JOIN personal_memory_embeddings
        ON personal_facts.id = personal_memory_embeddings.fact_id
    """).fetchall()

    connection.close()

    results = []

    for fact_id, category, fact, stored_embedding in rows:

        stored_vector = json.loads(stored_embedding)

        score = cosine_similarity(
            query_embedding,
            stored_vector
        )

        results.append({
            "id": fact_id,
            "category": category,
            "fact": fact,
            "similarity": score
        })

    results.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    return results[:limit]
