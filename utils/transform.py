import json
import os


def transform_data_and_store_data():
    with open(os.path.join(os.getcwd(), "data/recipes.json")) as f:
        json_data = json.load(f)
        transformed_data = []

        for r in json_data:
            exists = False

            for d in transformed_data:
                if d["url"] == r["url"]:
                    exists = True

            if not exists:
                transformed_data.append(
                    {
                        "id": r["id"],
                        "name": r["recipe_name"],
                        "ingredients": r["ingredients"],
                        "url": r["url"]
                    }
                )

        with open("cache/data.json", "w+", encoding="utf-8") as o:
            json.dump(transformed_data, o)
