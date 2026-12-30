# Local AI-Powered CRUD API

**Python With AI Internship - Batch 4 Mini Project**

**Student:** Dev Vrat

This is a small Python backend made using FastAPI. It can save notes, show them, update and delete them. It also connects to a local Llama AI model using Ollama and saves questions and answers in an SQLite database.

## Technologies used

- Python
- FastAPI
- SQLite
- SQLAlchemy
- Ollama
- Llama 3.2 (1B)
- Linux systemd

I selected `llama3.2:1b` because the project guide recommends it as a suitable option for most laptops and it needs less storage than the larger model.

## Project files

```text
local-ai-api/
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── ai.py
│   └── main.py
├── screenshots/
├── local-ai-api.service
├── requirements.txt
├── README.md
└── .gitignore
```

## How to install and run

Run these commands inside Ubuntu / WSL:

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip git curl
```

Install Ollama by following the instructions at https://ollama.com/download/linux, then download the model:

```bash
ollama pull llama3.2:1b
ollama list
```

Create and activate a virtual environment in the project folder:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Start the API:

```bash
uvicorn app.main:app --port 8000 --reload
```

Open this address in your browser:

`http://localhost:8000/docs`

Keep Ollama running when using the `/ai/ask` endpoint. The API uses the model name `llama3.2:1b` by default.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Home message |
| GET | `/health` | Check API status |
| POST | `/notes` | Create a note |
| GET | `/notes` | Get all notes |
| GET | `/notes/{note_id}` | Get one note |
| PUT | `/notes/{note_id}` | Update a note |
| DELETE | `/notes/{note_id}` | Delete a note |
| POST | `/ai/ask` | Ask the local AI |
| GET | `/ai/history` | See saved AI questions and answers |

The API returns 404 when a note ID does not exist. If Ollama is unavailable, `/ai/ask` returns a 503 response.

## Example requests

Create a note using `POST /notes`:

```json
{
  "title": "My first note",
  "content": "This is a test note for my project."
}
```

Ask AI using `POST /ai/ask`:

```json
{
  "question": "Explain Python in simple words."
}
```

## Running as a Linux service

First stop the manually running server with `Ctrl + C`. Check your Linux username:

```bash
whoami
```

Edit `local-ai-api.service` and replace `YOUR_USERNAME` in all three places with your actual Ubuntu username. Then run:

```bash
sudo cp local-ai-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now local-ai-api
systemctl status local-ai-api
```

To check logs:

```bash
journalctl -u local-ai-api -n 30 --no-pager
```

To restart after changing code:

```bash
sudo systemctl restart local-ai-api
```

## Problem faced and solution

One possible issue is that the AI endpoint cannot connect to Ollama if the Ollama service is stopped. I handled this in the API by returning a clear 503 error instead of letting the application crash. If it happens, Ollama can be started again and the request can be retried.

## Screenshots

Add your own actual screenshots in this folder after testing:

1. `screenshots/01-ollama-model.png` - `ollama list` and a successful model response.
2. `screenshots/02-crud-api.png` - Swagger docs showing CRUD endpoints and a successful request.
3. `screenshots/03-ai-history.png` - AI answer and the saved row in AI history.
4. `screenshots/04-service-restart.png` - systemd service running after restart.
5. `screenshots/05-service-logs.png` - journalctl logs showing requests.

These screenshots are not included yet. Capture them from your own system after completing the steps.

## Note

The SQLite database file is created automatically when the application starts. It is excluded from GitHub using `.gitignore`.
