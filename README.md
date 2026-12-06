# FastAPI Exercise

From this directory, create a virtual environment and install the dependencies:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Start the development server:

```sh
source .venv/bin/activate
python -m uvicorn main:app --reload
```

Open <http://127.0.0.1:8000/> for the API response or
<http://127.0.0.1:8000/docs> for the interactive API docs.

## Run the tests

From this directory, with the virtual environment active:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
```

The tests use FastAPI's `TestClient`; no running server or database is needed.
