# My First Tool

A minimal FastAPI app with a team members endpoint.

## Run the app

Activate the venv and start the server:

```bash
source venv/bin/activate
uvicorn main:app --reload
```

The server runs at `http://localhost:8000`.

## Endpoint

**GET /team** — returns a JSON list of team members.

```bash
curl http://localhost:8000/team
```

Interactive docs are available at `http://localhost:8000/docs`.
