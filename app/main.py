from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session
import requests

from . import models, schemas, ai
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Local AI-Powered CRUD API")


@app.get("/")
def home():
    return {"message": "Welcome to my Local AI CRUD API", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


# Create a new note
@app.post("/notes", status_code=201)
def create_note(data: schemas.NoteIn, db: Session = Depends(get_db)):
    note = models.Note(title=data.title, content=data.content)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


# Get all notes
@app.get("/notes")
def get_notes(db: Session = Depends(get_db)):
    return db.query(models.Note).all()


# Get one note using its ID
@app.get("/notes/{note_id}")
def get_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


# Update a note
@app.put("/notes/{note_id}")
def update_note(note_id: int, data: schemas.NoteIn,
                db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")

    note.title = data.title
    note.content = data.content
    db.commit()
    db.refresh(note)
    return note


# Delete a note
@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")

    db.delete(note)
    db.commit()
    return {"message": "Note deleted successfully"}


# Ask the local Llama model and save the conversation
@app.post("/ai/ask")
def ask_question(data: schemas.Question, db: Session = Depends(get_db)):
    try:
        answer = ai.ask_model(data.question)
    except requests.exceptions.ConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Ollama is not running. Start Ollama and try again."
        )
    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=503,
            detail="The AI model took too long to respond. Please try again."
        )
    except requests.exceptions.RequestException as error:
        raise HTTPException(status_code=503, detail=f"Ollama error: {error}")

    history = models.QAHistory(question=data.question, answer=answer)
    db.add(history)
    db.commit()
    db.refresh(history)

    return {"question": data.question, "answer": answer}


# Show saved AI questions and answers
@app.get("/ai/history")
def get_ai_history(db: Session = Depends(get_db)):
    return db.query(models.QAHistory).order_by(
        models.QAHistory.id.desc()
    ).all()
