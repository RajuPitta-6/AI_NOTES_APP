from fastapi import (APIRouter, UploadFile, File, Depends, HTTPException, UploadFile, BackgroundTasks)
from database.session import sessionLocal
from sqlalchemy.orm import session
from models.chunk_model import Chunk
from services.chunking import create_chunks



import shutil
import uuid
import os 
from pypdf import PdfReader
import easyocr
from database.session import get_db

from models.upload_model import Upload
from models.note_model import Note

router = APIRouter(prefix="/upload", tags=["Upload"])

# Backgound task
def process_file(file_path :  str, upload_id : int):

    db = sessionLocal()
    try :
        extracted_text = ""
        # PDF processing
        if file_path.endswith(".pdf"):
            reader  = PdfReader(file_path)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    extracted_text += text

        # Image ocr
        elif file_path.endswith((".png", ".jpg", ".jpeg")):
            reader = easyocr.Reader(["en"])
            result = reader.readtext(file_path, detail=0)
            extracted_text = "".join(result)

        upload = db.query(Upload).filter(upload_id == Upload.id).first()

        if upload:
            # save full text
            upload.extracted_text = extracted_text
            db.commit()
            print("Extractrd text save sucessfully")

            # create chunks
            chunks = create_chunks(extracted_text)

            # save chunks
            for chunk_text in chunks:
                new_chunk = Chunk(content = chunk_text, upload_id = upload.id)
                db.add(new_chunk)
                db.commit()
            print("chunks creation and savied sucessfully")                

        
    except Exception as e:
        print(f"Processing Error :{e}")

    finally:
        db.close()

# Upload API
@router.post("/note_id")
async def upload_file(note_id : int , backgound_task : BackgroundTasks, file:UploadFile = File(...), db : session = Depends(get_db)):
    note = db.query(Note).filter(Note.id == note_id).first()

    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    # Allowed file types

    allowed_types = {
        "image/png" : "images",
        "image/jpeg" : "image",
        "application/pdf" : "pdfs"
    }

    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="only png, jpg, pdf allowed")
    
    try:
        # file category
        folder_name = allowed_types[file.content_type]

        # create unique file name
        unique_filename = (f"{uuid.uuid4()}_{file.filename}")

        # create file path
        file_path = (f"upload/{folder_name}/{unique_filename}")

        # create folder if not exit
        os.makedirs(f"upload/{folder_name}", exist_ok=True)

        # save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)


        # store meta data in database
        new_upload = Upload(
            filename = file.filename,
            stored_filename = unique_filename,
            filepath = file_path,
            file_type = folder_name,

            content_type = file.content_type,
            note_id = note_id
        )

        db.add(new_upload)
        db.commit()
        db.refresh(new_upload)
        #  Backgound task
        backgound_task.add_task(process_file, file_path, new_upload.id)

        return{
            "message" : "file uploaded sucessfully",

        }
    except Exception as e:
        db.rollback()

        raise HTTPException(status_code=500, detail=str(e))