# 🤖 AIA – Personal AI Assistant

**AIA (AI Assistant)** is a locally running personal AI assistant built with Python, Streamlit, and Ollama. It uses the Qwen 2.5 language model to provide conversational AI capabilities and a personal memory system.

The project explores how local Large Language Models (LLMs), semantic search, and persistent memory can work together to create a more personalized AI experience.

## ✨ Features

- **Local AI Chat:** Interact with a locally running Qwen 2.5 model through Ollama.
- **Personal Memory:** Save, view, edit, and delete personal facts.
- **Automatic Memory Extraction:** Extract relevant personal facts from conversations.
- **Semantic Memory Search:** Use vector embeddings to retrieve relevant information.
- **Embedding Synchronization:** Automatically update embeddings when personal facts change.
- **Conversation History:** Create, reopen, and continue previous conversations.
- **Memory Management:** Manage stored personal information through the interface.
- **Modern Interface:** A Streamlit dashboard with a custom AIA robot mascot and light-themed design.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | User interface |
| Ollama | Local LLM runtime |
| Qwen 2.5 | Language model |
| Nomic Embed Text | Text embedding model |
| SQLite | Local data storage |
| Requests | API communication |

## 🏗️ Project Structure

```text
AIA-Personal-AI-Assistant/
│
├── app.py
├── ai_brain.py
├── personal_memory.py
├── memory.py
├── embeddings.py
│
├── static/
│   ├── aia_robot.png
│   └── style.css
│
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Requirements

- Python 3.9 or newer
- Ollama
- Qwen 2.5 model
- Nomic Embed Text model

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/AIA-Personal-AI-Assistant.git
cd AIA-Personal-AI-Assistant
```

Replace `YOUR-USERNAME` with your GitHub username.

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**macOS / Linux**
```bash
source venv/bin/activate
```

**Windows**
```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama models

```bash
ollama pull qwen2.5:latest
ollama pull nomic-embed-text:latest
```

Make sure Ollama is running.

### 5. Run AIA

```bash
streamlit run app.py
```

## 🧠 How It Works

AIA combines three main components:

1. **AI Brain:** Communicates with the local Qwen model to generate responses.
2. **Personal Memory:** Stores personal facts and conversation information in SQLite.
3. **Semantic Search:** Converts personal facts into vector embeddings using Nomic Embed Text and retrieves relevant information based on similarity.

All personal memory data is stored locally on the user's machine.

## 🔒 Privacy

AIA is designed around local AI processing.

- Conversations and personal facts are stored in a local SQLite database.
- The language model runs through Ollama.
- The local database is not included in this repository.

## 🎯 Project Goal

The goal of AIA is to explore the development of a personal AI assistant with persistent memory, semantic retrieval, and locally hosted language models.

This is an evolving learning and development project.

## 🔮 Future Improvements

- Improved memory intelligence and retrieval.
- Better context management.
- More advanced AI reasoning.
- Voice interaction.
- Document and PDF understanding.
- Expanded personalization features.

## 👨‍💻 Author

Developed as a personal AI engineering and learning project.

**AIA – Smarter. More Personal. Always with You.**

## 📄 License

This project is available under the MIT License. Add a `LICENSE` file to the repository before treating it as formally licensed.
