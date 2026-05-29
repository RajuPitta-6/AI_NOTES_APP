from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database.session import get_db
from models.note_model import Note
from models.upload_model import Upload

from schemas.note_schema import (NoteCreate, NoteResponce, NoteUpdate)


router = APIRouter(prefix="/notes", tags=["Notes"])


@router.post("/", response_model=NoteResponce)
async def create_note(note : NoteCreate, db : Session = Depends(get_db)):
    try:
        new_note =Note(
        title = note.title,
        content = note.content
        )

        db.add(new_note)
        db.commit()
        db.refresh(new_note)
        return new_note
    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=500, detail=f"Failed to create note :{e}"
        )


@router.get("/")
async def get_notes(page : int = Query(1, ge = 1), limit : int = Query(5, ge=1),db : Session = Depends(get_db)):
    try:
        notes = db.query(Note).all()
        # skip value
        skip = (page - 1) * limit

         # Total notes 
        total_notes = db.query(Note).count()

        notes = db.query(Note).offset(skip).limit(limit).all()
        return {
        "total_notes" : total_notes,
        "pages" : page,
        "limit" : limit,
        "data" : notes
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=e)
    
@router.get("/search")
async def search_notes(query:str , db : Session = Depends(get_db)):

    # search inside note content
    matching_notes = db.query(Note).filter(Note.content.ilike(f"%{query}%")).all()

    # search inside extracted pdf/image text
    matching_uploads = db.query(Upload).filter(Upload.extracted_text.ilike(f"%{query}%")).all()

    return{
        "query" : query,
        "matching_note" : matching_notes,
        "matching_uploads" : matching_uploads
    }

@router.get("/{id}", response_model=NoteResponce)
async def get_note(note_id :int, db : Session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == note_id).first()

    if not note:
        raise HTTPException(
            status_code=404, detail="Note not found"
        )
    
    return note

    

