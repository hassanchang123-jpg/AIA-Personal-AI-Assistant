import requests
from embeddings import (
    search_semantic_memory,
    initialize_embedding_table
)

from memory import (
    initialize_database,
    save_message,
    get_history
)
from personal_memory import (
    initialize_personal_memory,
    retrieve_relevant_facts,
    extract_personal_facts,
    save_fact,
    get_personal_facts
)

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:latest"

def get_direct_memory(question):
    facts = get_personal_facts()

    question_lower = question.lower()

    keywords = {
        "name": ["name", "who am i", "who i am"],
        "education": ["education", "degree", "qualification", "study"],
        "profession": ["profession", "job", "work", "career"],
        "learning": ["learning", "learn", "skills", "goals"]
    }

    matched_facts = []

    for category, fact in facts:
        category_lower = category.lower()
        fact_lower = fact.lower()

        for key, terms in keywords.items():
            if any(term in question_lower for term in terms):
                if key in category_lower or any(
                    term in fact_lower for term in terms
                ):
                    matched_facts.append(
                        f"{category}: {fact}"
                    )
                    break

    return matched_facts


def ask_ai(question, chat_id=None):

    # Save the user's message in the selected conversation.
    save_message("user", question, chat_id)

    # Automatically extract and save personal facts.
    new_facts = extract_personal_facts(question)

    for fact in new_facts:
        save_fact(fact["category"], fact["fact"])

    # Retrieve history from this conversation only.
    history = get_history(limit=20, chat_id=chat_id)

    conversation = ""

    for role, message in history:
        if role == "user":
            conversation += f"User: {message}\n"
        else:
            conversation += f"AIA: {message}\n"

    

    
    # Retrieve relevant personal facts

    direct_facts = get_direct_memory(question)

    if direct_facts:
        personal_context = "\n".join(direct_facts)

    else:
        semantic_results = search_semantic_memory(question, limit=3)

        if semantic_results:
            personal_context = "\n".join(
                f"{item['category']}: {item['fact']}"
                for item in semantic_results
            )
        else:
            relevant_facts = retrieve_relevant_facts(question)
            personal_context = "\n".join(relevant_facts)
    prompt = f"""
You are AIA, my personal AI assistant.

Your name is AIA. Never introduce yourself as Qwen.

Your responsibilities:
1. Answer questions clearly.
2. Help organize daily tasks.
3. Provide useful suggestions.
4. Explain technical concepts simply.
5. Be friendly and professional.

Important personal information about the user:
{personal_context}

Previous conversation:
{conversation}


Do not invent personal facts.Use the saved personal information below when answering questions about the user.

IMPORTANT RULES:
1. If the answer exists in saved personal information, use it.
2. Never say the user has not provided information when it is present in memory.
3. Do not guess or invent personal information.
4. If information is not available, clearly say you do not know.
5. Use previous conversation history when relevant.
6. Keep answers clear, natural and concise.

AIA:
"""

    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=180
    )

    response.raise_for_status()

    answer = response.json()["response"]

    # Save the assistant's response in the same conversation.
    save_message("assistant", answer, chat_id)

    return answer


if __name__ == "__main__":

    initialize_database()
    initialize_personal_memory()

    print("AIA is ready! Type 'exit' to quit.")

    while True:

        question = input("\nYou: ")

        if question.lower() in ["exit", "quit"]:
            print("AIA: Goodbye!")
            break

        answer = ask_ai(question)

        print("\nAIA:", answer)
