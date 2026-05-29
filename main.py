from fastapi import FastAPI
from database.connection import Base, engine
from models.note_model import Note
from models.upload_model import Upload
from routers import notes, uploads, chat
from fastapi.staticfiles import StaticFiles




app = FastAPI()

Base.metadata.create_all(bind = engine)

app.include_router(notes.router)
app.include_router(uploads.router)
app.include_router(chat.router)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/")
async def home():
    return{
        "message" : "Backend Running"
    }