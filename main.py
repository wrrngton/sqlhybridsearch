import argparse
import os
import sqlite3
from flask import Flask, render_template, request
from core.search import search
from utils.db import (create_search_table, create_vector_table, get_db,
                      init_db, seed_db)
from utils.transform import transform_data_and_store_data

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/search", methods=["POST"])
def search_docs():
    conn = get_db()
    results = search(request.get_json().get("query"), 10, conn)
    return {"hits": results}
