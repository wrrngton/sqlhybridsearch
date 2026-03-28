import sqlite3

import sqlite_vec
from sentence_transformers import SentenceTransformer
from sqlite_vec import serialize_float32

from utils.rrf import rrf

model = SentenceTransformer("all-MiniLM-L6-v2")


def search(query: str, limit: int, conn) -> list[dict]:
    # Vector results
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)

    query_embedding = model.encode(query)
    cur = conn.cursor()

    # Keyword results
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    safe_query = f'"{query}"'
    kw_results = cur.execute(
        """
        SELECT
            rowid as id,
            *,
            -bm25(search_index, 8.0, 2.0) as kw_score
        FROM search_index
        WHERE search_index MATCH ?
        ORDER BY kw_score DESC
        LIMIT ?
        """,
        (safe_query, limit),
    ).fetchall()

    # Vector results
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)

    query_embedding = model.encode(query)
    vector_results = cur.execute(
        """
        SELECT
            r.*,
            v.distance as vec_score
        FROM vec_table v
        JOIN recipes r ON r.id = v.id
        WHERE v.embedding MATCH ?
        AND k = ?
        ORDER BY v.distance
        """,
        [serialize_float32(query_embedding), limit],
    ).fetchall()

    kw_results_as_dict = [dict(row) for row in kw_results]
    vector_results_as_dict = [dict(row) for row in vector_results]

    rrf_ranked_docs = rrf(kw_results, vector_results)

    final_results = []
    temp_id_store = []

    for item in rrf_ranked_docs:
        doc_id = item[0]
        rrf_score = item[1]
        new_dict = {
            "id": doc_id,
            "rrf_score": rrf_score
        }

        for result in kw_results_as_dict:
            if result["id"] == doc_id and doc_id not in temp_id_store:
                new_dict = {**new_dict, **result}
                final_results.append(new_dict)
                temp_id_store.append(doc_id)

        for result in vector_results_as_dict:
            if result["id"] == doc_id and doc_id not in temp_id_store:
                new_dict = {**new_dict, **result}
                final_results.append(new_dict)
                temp_id_store.append(doc_id)
            elif result["id"] == doc_id and doc_id in temp_id_store:
                new_dict["vec_score"] = result["vec_score"]

    return final_results
