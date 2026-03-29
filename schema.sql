DROP TABLE IF EXISTS recipes;
DROP TABLE IF EXISTS search_index;
DROP TABLE IF EXISTS vec_index;

CREATE TABLE IF NOT EXISTS recipes(
  id INTEGER PRIMARY KEY AUTOINCREMENT, 
  recipe_id INTEGER,  
  name TEXT NOT NULL, 
  ingredients TEXT NOT NULL
);

CREATE virtual TABLE IF NOT EXISTS search_index USING fts5(
  name, 
  ingredients, 
  content='recipes', 
  content_rowid='id'
);

CREATE VIRTUAL TABLE IF NOT EXISTS vec_table USING vec0(
  id INTEGER PRIMARY KEY, 
  embedding float[384]
);
