import sqlite3
from sqlite_vec import serialize_float32
from sentence_transformers import SentenceTransformer

def rrf(kw_results: list, vec_results: list) -> list[float]:
    k = 60
    rrf_scores = {}

    kw_ranks = {d["id"]: i + 1 for i, d in enumerate(kw_results)}
    vec_ranks = {d["id"]: i + 1 for i, d in enumerate(vec_results)}
    vec_kw_union = kw_ranks | vec_ranks.keys()

    for doc in vec_kw_union:
        score = 0

        if doc in kw_ranks:
            score += 1 / (k + kw_ranks[doc])

        if doc in vec_ranks:
            score += 1 / (k + vec_ranks[doc])

        rrf_scores[doc] = score

    final_scores = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)
    return final_scores

def search(query: str, limit: int, conn: sqlite3.Connection, model: SentenceTransformer) -> list[dict]:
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

    final_rankings = rrf(kw_results_as_dict, vector_results_as_dict)
    
    final_results = []
    temp_id_store = []

    for item in final_rankings:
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
