import sqlite3

DB_NAME = "memory.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def initialize_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS chat_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL DEFAULT 'New Chat',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (chat_id) REFERENCES chat_sessions(id)
        )
    """)

    old_count = connection.execute(
        "SELECT COUNT(*) FROM conversations"
    ).fetchone()[0]

    new_count = connection.execute(
        "SELECT COUNT(*) FROM chat_messages"
    ).fetchone()[0]

    if old_count > 0 and new_count == 0:
        cursor = connection.execute(
            "INSERT INTO chat_sessions (title) VALUES (?)",
            ("Previous Conversations",)
        )

        chat_id = cursor.lastrowid

        connection.execute("""
            INSERT INTO chat_messages
                (chat_id, role, message, created_at)
            SELECT ?, role, message, created_at
            FROM conversations ORDER BY id
        """, (chat_id,))

    connection.commit()
    connection.close()


def create_chat(title="New Chat"):
    connection = get_connection()

    cursor = connection.execute(
        "INSERT INTO chat_sessions (title) VALUES (?)",
        (title,)
    )

    chat_id = cursor.lastrowid
    connection.commit()
    connection.close()

    return chat_id


def get_chats():
    connection = get_connection()

    chats = connection.execute("""
        SELECT id, title, created_at, updated_at
        FROM chat_sessions
        ORDER BY updated_at DESC, id DESC
    """).fetchall()

    connection.close()
    return chats


def save_message(role, message, chat_id=None):
    connection = get_connection()

    if chat_id is None:
        result = connection.execute("""
            SELECT id FROM chat_sessions
            ORDER BY id DESC LIMIT 1
        """).fetchone()

        if result:
            chat_id = result[0]
        else:
            cursor = connection.execute(
                "INSERT INTO chat_sessions (title) VALUES ('New Chat')"
            )
            chat_id = cursor.lastrowid

    connection.execute("""
        INSERT INTO chat_messages (chat_id, role, message)
        VALUES (?, ?, ?)
    """, (chat_id, role, message))

    if role == "user":
        connection.execute("""
            UPDATE chat_sessions
            SET title = CASE
                WHEN title = 'New Chat' THEN ?
                ELSE title
            END,
            updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (message[:45], chat_id))
    else:
        connection.execute("""
            UPDATE chat_sessions
            SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (chat_id,))

    connection.commit()
    connection.close()


def get_history(limit=10, chat_id=None):
    connection = get_connection()

    if chat_id is None:
        result = connection.execute("""
            SELECT id FROM chat_sessions
            ORDER BY updated_at DESC, id DESC LIMIT 1
        """).fetchone()

        if not result:
            connection.close()
            return []

        chat_id = result[0]

    history = connection.execute("""
        SELECT role, message
        FROM chat_messages
        WHERE chat_id = ?
        ORDER BY id DESC
        LIMIT ?
    """, (chat_id, limit)).fetchall()

    connection.close()
    return history[::-1]


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully.")
    print("Saved chats:", get_chats())
