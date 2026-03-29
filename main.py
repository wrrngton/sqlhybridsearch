import json
import os
import sqlite3
import sys

from search import search

import sqlite_vec
from sentence_transformers import SentenceTransformer
from sqlite_vec import serialize_float32

model = SentenceTransformer("all-MiniLM-L6-v2")


def get_db():
    DATABASE = "recipes.db"
    if not os.path.exists("recipes.db"):
        with open("recipes.db", "w+") as f:
            pass
    conn = sqlite3.connect("recipes.db")
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)
    return conn


def init_db():
    conn = get_db()
    with open("schema.sql") as f:
        conn.executescript(f.read())


def seed_db():
    conn = get_db()
    cur = conn.cursor()

    # Seed recipes table
    with open(os.path.join(os.getcwd(), "recipes.json")) as f:
        json_data = json.load(f)
        rows = [(r["id"], r["name"], r["ingredients"]) for r in json_data]
        cur.executemany(
            "INSERT INTO recipes (recipe_id, name, ingredients) VALUES (?, ?, ?)",
            rows,
        )

    # Seed fst5 table
    cur.execute(
        "INSERT INTO search_index(rowid, name, ingredients) SELECT rowid, name, ingredients FROM recipes"
    )

    # Seed vector table
    cur.row_factory = sqlite3.Row
    documents = cur.execute("SELECT id, name FROM recipes").fetchall()
    document_titles = [doc["name"] for doc in documents]
    embeddings = model.encode(document_titles)

    docs_with_embeddings = []
    for i, doc in enumerate(documents):
        doc_tuple = (doc["id"], embeddings[i])
        docs_with_embeddings.append(doc_tuple)

    with conn:
        for doc in docs_with_embeddings:
            conn.execute(
                "INSERT INTO vec_table(id, embedding) VALUES(?, ?)",
                [doc[0], serialize_float32(doc[1])],
            )

def perf_search(query: str, limit: int):
    conn = get_db()
    rrf_docs = search(query, limit, conn, model)

    for doc in rrf_docs:
        print(f"""
        ID: {doc["id"]}
        Name: {doc["name"]}
        KW score: {doc.get("kw_score") if doc.get("kw_score") else "none"}
        Vector score: {doc.get("vec_score") if doc.get("vec_score") else "none"}
        RRF score: {doc["rrf_score"]}
        """)

if __name__ == "__main__":
    func_name = sys.argv[1]
    if func_name == "init_db":
        init_db()
    if func_name == "seed_db":
        seed_db()
    if func_name == "search":
        perf_search(sys.argv[2], sys.argv[3])
