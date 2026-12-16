import sqlite3
import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:latest"
DB_NAME = "memory.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def initialize_personal_memory():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS personal_facts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            fact TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()




def analyze_memory_with_ai(category, old_fact, new_fact):

    prompt = f"""
You manage a user's personal memory.

Compare these two facts carefully.

Category: {category}
Existing information: {old_fact}
New information: {new_fact}

Choose one action:

UPDATE:
Only when the new information clearly says the old information
has changed, is incorrect, or is no longer true.

APPEND:
When the new information adds a new skill, course, interest,
experience, or detail. Both facts can remain true.

IGNORE:
When the new information is identical or already included.

Important examples:

Existing: I am learning Python
New: I am learning FastAPI
Decision: append

Existing: I am a WordPress developer
New: I am now an AI developer
Decision: update

Existing: I enjoy photography
New: I enjoy photography
Decision: ignore

Never assume that learning something new means an old skill
or profession has been replaced.

Return only JSON:
{{"action": "append"}}
"""

    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "format": "json"
    }

    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        decision = json.loads(result["response"])

        action = decision.get("action", "").lower()

        if action in ["update", "append", "ignore"]:
            return action

        return "append"

    except Exception as error:

        print("AI memory decision error:", error)

        return "append"


def save_fact(category, fact):

    category = category.strip()
    fact = fact.strip()

    if category.lower() == "skills" and any(
        word in fact.lower()
        for word in ["learning", "learn", "studying", "study"]
    ):
        category = "Learning"

    connection = get_connection()

    cursor = connection.execute("""
        SELECT id, fact FROM personal_facts
        WHERE category = ?
        ORDER BY id DESC
        LIMIT 1
    """, (category,))

    existing_fact = cursor.fetchone()

    if existing_fact is None:

        cursor = connection.execute("""
            INSERT INTO personal_facts (category, fact)
            VALUES (?, ?)
        """, (category, fact))

        fact_id = cursor.lastrowid
        updated_fact = fact

        print("New personal fact saved!")

    else:

        fact_id = existing_fact[0]
        old_fact = existing_fact[1]

        action = analyze_memory_with_ai(
            category,
            old_fact,
            fact
        )

        if action == "ignore":
            connection.commit()
            connection.close()
            print("This fact already exists.")
            return

        elif action == "update":
            updated_fact = fact
            print("Previous personal fact replaced!")

        else:
            updated_fact = old_fact + "; " + fact
            print("Additional personal information saved!")

        connection.execute("""
            UPDATE personal_facts
            SET fact = ?
            WHERE id = ?
        """, (updated_fact, fact_id))

    connection.commit()
    connection.close()

    sync_fact_embedding(fact_id, updated_fact)

def add_fact(category, fact):

    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO personal_facts (category, fact)
        VALUES (?, ?)
    """, (category, fact))

    fact_id = cursor.lastrowid

    connection.commit()
    connection.close()

    sync_fact_embedding(fact_id, fact)


def get_personal_facts():
    connection = get_connection()

    facts = connection.execute("""
        SELECT category, fact
        FROM personal_facts
        ORDER BY id
    """).fetchall()

    connection.close()
    return facts


def get_personal_facts_with_ids():
    connection = get_connection()

    facts = connection.execute("""
        SELECT id, category, fact
        FROM personal_facts
        ORDER BY id
    """).fetchall()

    connection.close()
    return facts


def update_fact(fact_id, category, fact):

    connection = get_connection()

    cursor = connection.execute("""
        UPDATE personal_facts
        SET category = ?, fact = ?
        WHERE id = ?
    """, (category, fact, fact_id))

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    if updated:
        sync_fact_embedding(fact_id, fact)

    return updated


def delete_fact(fact_id):

    connection = get_connection()

    cursor = connection.execute("""
        DELETE FROM personal_facts
        WHERE id = ?
    """, (fact_id,))

    deleted = cursor.rowcount > 0

    if deleted:
        connection.execute("""
            DELETE FROM personal_memory_embeddings
            WHERE fact_id = ?
        """, (fact_id,))

    connection.commit()
    connection.close()

    return deleted



def sync_fact_embedding(fact_id, fact):
    try:
        from embeddings import save_fact_embedding
        save_fact_embedding(fact_id, fact)
    except Exception as error:
        print("Embedding synchronization error:", error)


def extract_personal_facts(message):
    prompt = f"""
Identify important personal information from this user message.

Extract facts about:

- Name
- Education
- Profession
- Skills
- Learning goals
- Hobbies
- Interests
- Preferences
- Family information
- Personal goals

Return ONLY valid JSON in this format:

{{
    "facts": [
        {{
            "category": "Profession",
            "fact": "I am a WordPress developer"
        }}
    ]
}}

If there is no important personal information, return:
{{"facts": []}}

User message: {message}
"""

    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "format": "json"
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=180
    )

    response.raise_for_status()

    result = response.json()
    data = json.loads(result["response"])

    return data.get("facts", [])

def retrieve_relevant_facts(question):
    facts = get_personal_facts()

    if not facts:
        return []

    facts_text = "\n".join(
        [f"{category}: {fact}" for category, fact in facts]
    )

    prompt = f"""
You are a personal memory retrieval assistant.

User question:
{question}

Available personal facts:
{facts_text}

Select only the facts that are useful for answering the question.

Return ONLY valid JSON in this format:

{{
    "relevant_facts": [
        "Profession: I am a WordPress developer"
    ]
}}

If no facts are relevant, return:
{{"relevant_facts": []}}
"""

    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "format": "json"
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=180
    )

    response.raise_for_status()

    result = response.json()
    data = json.loads(result["response"])

    return data.get("relevant_facts", [])
