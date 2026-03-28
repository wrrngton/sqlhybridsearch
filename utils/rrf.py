def rrf(kw_results: list, vec_results: list) -> list[float]:
    k = 60
    rrf_scores = {}

    kw_docs_and_scores = sorted(
        [{"id": d["id"], "score": d["kw_score"]}
         for d in kw_results],
        key=lambda x: x["score"],
        reverse=True,
    )

    vec_docs_and_scores = sorted(
        [{"id": d["id"], "score": ["vec_score"]} for d in vec_results],
        key=lambda x: x["score"],
        reverse=True,
    )

    kw_ranks = {d["id"]: i for i, d in enumerate(kw_docs_and_scores)}
    vec_ranks = {d["id"]: i for i, d in enumerate(vec_docs_and_scores)}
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
