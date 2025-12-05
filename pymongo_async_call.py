"""
Async FastAPI + PyMongo example that reads DB credentials from a YAML config.

Looks for a YAML file in this folder with either name:
 - config.YAML  (expected)

Expected YAML structure (top-level keys):
  USERNAME: "<your-username>"
  PASSWORD: "<your-password>"
"""

import os
from fastapi import FastAPI
# from motor.motor_asyncio import AsyncIOMotorClient
# PyMongo Async client import (migration recommended)
# https://www.mongodb.com/docs/languages/python/pymongo-driver/current/reference/migration/#migrate-to-pymongo-async
from pymongo import AsyncMongoClient

try:
    import yaml  # type: ignore
except Exception as _:
    yaml = None  # Will proceed without credentials if PyYAML is unavailable


def _load_credentials():
    """Load USERNAME and PASSWORD from a YAML file in the current directory.

    Returns a tuple (username, password) where values may be None if not configured.
    """
    cfg_dir = os.path.dirname(__file__)
    candidates = [
        os.path.join(cfg_dir, "config.YAML")
    ]

    if yaml is None:
        return None, None

    for path in candidates:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f) or {}
                username = data.get("USERNAME")
                password = data.get("PASSWORD")
                connector = data.get("MONGODB_CONNECTOR")
                return username, password, connector
            except Exception:
                # On any parsing/IO error, continue to next candidate
                continue
    return None, None


app = FastAPI()

_USER, _PASS, _CONN_STR = _load_credentials()

# Build the MongoDB URI, including credentials if available
_MONGO_URI = f"mongodb+srv://{_USER}:{_PASS}@{_CONN_STR}/?appName=Cluster0"

client = AsyncMongoClient(_MONGO_URI)
db = client["sample_airbnb"]
users = db["listingAndReviews"]


@app.get("/users_async")
async def get_users_async():
    cursor = users.find({})
    data = await cursor.to_list(length=100)  # NON-BLOCKING call
    return {"users": data}

if __name__ == "__main__":
    import uvicorn
    # Allows running via `python pymongo_call.py`, ensuring the venv is used
    uvicorn.run(app, host="0.0.0.0", port=8001)