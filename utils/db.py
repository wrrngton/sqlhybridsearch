import json
import os
import sqlite3
import sqlite_vec
from sqlite_vec import serialize_float32
from sentence_transformers import SentenceTransformer
model = SentenceTransformer("all-MiniLM-L6-v2")

def get_db():
    conn = sqlite3.connect("db/database.db")
    return conn


def init_db(conn):
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS recipes(id INTEGER PRIMARY KEY AUTOINCREMENT, recipe_id INTEGER,  name TEXT NOT NULL, ingredients TEXT NOT NULL)"
    )


def seed_db(conn):
    with open(os.path.join(os.getcwd(), "cache/data.json")) as f:
        json_data = json.load(f)
        rows = [(r["id"], r["name"], r["ingredients"]) for r in json_data]
        cur = conn.cursor()
        cur.executemany(
            "INSERT INTO recipes (recipe_id, name, ingredients) VALUES (?, ?, ?)",
            rows,
        )

def create_search_table(conn):
    cur = conn.cursor()
    cur.execute(
        "CREATE virtual TABLE IF NOT EXISTS search_index USING fts5(name, ingredients, content='recipes', content_rowid='id')"
    )
    cur.execute(
        "INSERT INTO search_index(rowid, name, ingredients) SELECT rowid, name, ingredients FROM recipes"
    )

def create_vector_table(conn):
    # Vector search
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)

    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    documents = cur.execute("SELECT id, name, ingredients FROM recipes").fetchall()
    document_titles = [doc["name"] for doc in documents]
    embeddings = model.encode(document_titles)
    
    docs_with_embeddings = []
    for i, doc in enumerate(documents):
        doc_tuple = (doc["id"], embeddings[i])
        docs_with_embeddings.append(doc_tuple)

    cur.execute("CREATE VIRTUAL TABLE vec_table USING vec0(embedding float[384])")

    with conn:
        for doc in docs_with_embeddings:
            conn.execute("INSERT INTO vec_table(rowid, embedding) VALUES(?, ?)",
                        [doc[0], serialize_float32(doc[1])]
                       )
    # for doc in documents:
    #     embedding = model.encode()



