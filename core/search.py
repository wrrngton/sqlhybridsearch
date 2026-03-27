import sqlite3

import sqlite_vec
from sentence_transformers import SentenceTransformer
from sqlite_vec import serialize_float32

model = SentenceTransformer("all-MiniLM-L6-v2")

def search(query: str, limit: int, conn) -> list[dict]:
    # Keyword results
    cur = conn.cursor()
    results = cur.execute(
        "SELECT rowid, name, ingredients, rank FROM search_index WHERE name match ? LIMIT ?",
        (query, limit),
    ).fetchall()

    # Vector results
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)

    query_embedding = model.encode(query)
    results = cur.execute(
        """
    SELECT
        r.*,
        v.distance
    FROM vec_table v
    JOIN recipes r ON r.id = v.rowid
    WHERE v.embedding MATCH ?
    AND k = 10
    ORDER BY v.distance
    LIMIT ? 
    """,
        [serialize_float32(query_embedding), limit],
    ).fetchall()
    print(results)
