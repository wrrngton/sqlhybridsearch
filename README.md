# SQLite hybrid search 

You don't need fancy APIs to power lightweight search applications. A simple SQLite local database with some extensions does the trick.

- [Fts5](https://www.sqlite.org/fts5.html) for bm25 / lexical search
- [Sqlite_vec](https://github.com/asg017/sqlite-vec) for vector search
- [Sentence transformers](https://pypi.org/project/sentence-transformers/) for embeddings
- Flask for the api/frontend

You can play around with the search here: [hybs.jezl.xyz](https://hybs.jezl.xyz)
