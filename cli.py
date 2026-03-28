import argparse
import os
import sqlite3

from core.search import search
from utils.db import (create_search_table, create_vector_table, get_db,
                      init_db, seed_db)
from utils.transform import transform_data_and_store_data

def main():
    parser = argparse.ArgumentParser(description="Search CLI")
    subparsers = parser.add_subparsers(
        dest="command", help="available commands")
    subparsers.add_parser("init-db", help="Init database")
    subparsers.add_parser("transform-data", help="transform dat")

    search_subparser = subparsers.add_parser("search", help="Search")
    search_subparser.add_argument("query", type=str, help="Query to perform")
    search_subparser.add_argument("limit", type=int, help="Num of results to return")

    args = parser.parse_args()

    match args.command:
        case "init-db":
            conn = get_db()
            init_db(conn)
            seed_db(conn)
            create_search_table(conn)
            create_vector_table(conn)
            conn.commit()
            conn.close()
        case "search":
            conn = get_db()
            search(args.query, args.limit, conn)
        case "transform-data":
            transform_data_and_store_data()

if __name__ == "__main__":
    main()
