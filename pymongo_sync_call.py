"""
Originally a "sync" FastAPI + PyMongo example that reads DB credentials from a YAML
config. Updated to demonstrate a truly async PyMongo operation because
AsyncCollection.find() itself is synchronous (it returns an AsyncCursor that you then
iterate over asynchronously). To avoid confusion, this example now uses an async
write operation (update_one with upsert) which is awaited.

Looks for a YAML file in this folder with either name:
 - config.YAML  (expected)

Expected YAML structure (top-level keys):
  USERNAME: "<your-username>"
  PASSWORD: "<your-password>"
"""

import os
import random
from datetime import datetime
from fastapi import FastAPI
from pymongo import MongoClient
from pymongo import WriteConcern

try:
    import yaml  # type: ignore
except Exception as _:
    yaml = None  # Proceed without credentials if PyYAML isn't available


def _load_credentials():
    """Load USERNAME and PASSWORD from a YAML file in the current directory.

    Returns a tuple (username, password) where values may be None if not configured.
    """
    cfg_dir = os.path.dirname(__file__)
    candidates = [
        os.path.join(cfg_dir, "config.YAML")
    ]

    if yaml is None:
        return None, None, None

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
    return None, None, None


_USER, _PASS, _CONN_STR = _load_credentials()

# Build the MongoDB URI, including credentials if available
_MONGO_URI = f"mongodb+srv://{_USER}:{_PASS}@{_CONN_STR}/?appName=Cluster0"

client = MongoClient(
    _MONGO_URI,
    maxPoolSize=50,
    serverSelectionTimeoutMS=3000,
    connectTimeoutMS=30000,
    socketTimeoutMS=10000,
    retryWrites=True,
)


#client = MongoClient(_MONGO_URI)
db = client["sample_airbnb"]
users = db.get_collection("listingsAndReviews").with_options(
    write_concern=WriteConcern(w=1, j=False)
)

USER_IDS: list = []

'''
@asynccontextmanager
async def lifespan(app: FastAPI):
    global USER_IDS
    docs = list(users.find({}, {"_id": 1}).limit(50000))
    USER_IDS = [d["_id"] for d in docs]
    yield
'''

from anyio import to_thread
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # This is the standard way to limit the 'def' thread pool in FastAPI/AnyIO.
    # It sets the 'tokens' (available seats) in the thread pool to 1.
    to_thread.current_default_thread_limiter().total_tokens = 1

    global USER_IDS
    # We run the initial sync DB fetch in a thread so it doesn't block startup
    docs = await to_thread.run_sync(lambda: list(users.find({}, {"_id": 1}).limit(50000)))
    USER_IDS = [d["_id"] for d in docs]

    print(f"Thread limit set to 1. Loaded {len(USER_IDS)} IDs.")
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/users_sync")
def update_reviews_sync():
    n=random.randint(50,99)
    doc_ids = random.sample(USER_IDS, n)
    #print(doc_ids)
    result = users.update_many(
        {"_id": {"$in": doc_ids}},
        {"$set": {"last_review": datetime.utcnow()}},
        upsert=False,
    )
    #print("Modified count:",result.modified_count)
    return {"ok": True}


@app.get("/complex_sync")
def complex_task_sync():
    pipeline = [
        # 1. Filter high-rated listings (Match)
        {"$match": {"review_scores.review_scores_rating": {"$gte": 95}}},
        # 2. Sort by price descending (Sort)
        {"$sort": {"price": -1}},
        # 3. Reshape the document (Project)
        {"$project": {
            "name": 1,
            "summary": 1,
            "host_name": "$host.host_name",
            "review_count": {"$size": "$reviews"}
        }},
        # 4. Limit results
        {"$limit": 20}
    ]

    # In sync PyMongo, aggregate returns a cursor.
    # list() blocks the thread until the DB sends all 20 documents.
    cursor = users.aggregate(pipeline)
    results = list(cursor)

    return results


if __name__ == "__main__":
    import uvicorn
    # Allows running via `python pymongo_call.py`, ensuring the venv is used
    uvicorn.run(app, host="0.0.0.0", port=8000)
