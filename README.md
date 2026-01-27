
# FastAPI + PyMongo (Sync & Async) Demo

This folder contains a minimal FastAPI application implemented twice:
- Synchronous using PyMongo
- Asynchronous using PyMongo's async client

A simple Locust script is provided to compare performance characteristics of the two approaches.


## Prerequisites
- Python 3.10+ recommended
- A MongoDB Atlas cluster (or any reachable MongoDB instance) with the sample dataset loaded
- https://www.mongodb.com/resources/basics/databases/sample-database
- Network access to the database (allow your IP in Atlas Network Access)


## Setup
1) Create and activate a virtual environment (recommended)
   - macOS/Linux:
     - python3 -m venv .venv && source .venv/bin/activate
   - Windows (PowerShell):
     - py -m venv .venv; .\.venv\Scripts\Activate.ps1

2) Install dependencies
   - pip install -r requirements.txt

3) Provide database credentials via YAML
   - In this directory, create a file named `config.YAML` with the following structure:
     
       USERNAME: "your_db_username"
       PASSWORD: "your_db_password"

   Notes:
   - The apps read `config.YAML` from the same directory as the scripts.
   - Do NOT commit real credentials to source control.
   - Ensure your user has permissions to read the `sample_airbnb` dataset, or adjust the code to point at a collection you have.


## Running the APIs
Two independent apps are provided. You can run either or both.

Synchronous API (port 8000):
- python pymongo_sync_call.py
- Endpoint: GET http://127.0.0.1:8000/users_sync

Asynchronous API (port 8001):
- python pymongo_async_call.py
- Endpoint: GET http://127.0.0.1:8001/users_async

You can quickly verify with curl:
- curl http://127.0.0.1:8000/users_sync
- curl http://127.0.0.1:8001/users_async


## Load Testing with Locust
The `load_test.py` file defines a single Locust user that calls either the sync or async endpoint. Toggle which test runs by commenting/uncommenting the `@task` functions inside `load_test.py`.

1) Start the target API you want to test (sync or async)
2) In another terminal, run Locust against the corresponding host:

   - For the sync API
   Comment out the async task decorator in `load_test.py` and then run:
   locust -f load_test.py --host http://127.0.0.1:8000

   - For the async API
   Comment out the sync task decorator in `load_test.py` and then run:
   locust -f load_test.py --host http://127.0.0.1:8001
   
3) Open the Locust web UI at http://127.0.0.1:8089
4) Example test parameters used in our experiments:
   - Number of users: 10000
   - Spawn rate: 25 users/second
   - Duration: 20 minutes
5) Start the test and capture results/graphs from the Locust UI.

Reference result images are included in this folder:
- data_graph_sync.png
- data_stats_sync.png
- data_graph_async.png
- data_graph_async_1.png
- data_stats_async.png
- data_stats_async_1.png


## Troubleshooting
- Authentication failures: verify `config.YAML` values and that the user has DB access.
- Connection timeouts: ensure your IP is allowed in Atlas and that the SRV connection string is reachable.
- Large payloads: both endpoints fetch many documents from `sample_airbnb.listingAndReviews`. You can limit the result set in code if needed.
- Dependencies: if `locust` command is not found, ensure the virtual environment is active and requirements installed.
- To kill the process when you get the address already in, use error: lsof -i :8000          


## Notes
- The examples build a MongoDB URI using the username and password from `config.YAML` and point to the sample dataset. Adjust the URI, database, and collection as needed for your environment.
- These scripts are minimal and intended for demo/benchmark purposes only. For production, consider environment-based configuration, connection pooling controls, pagination, and sensitive data handling.
