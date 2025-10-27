import os, json
def load_config(path=None):
    path = path or os.environ.get("CONFIG_PATH","api/config/config.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
