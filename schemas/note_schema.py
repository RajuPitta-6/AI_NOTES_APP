from pydantic import BaseModel
from typing import List
from schemas.upload_schema import UploadResoponce

# creaate note
class NoteCreate(BaseModel):
   
    title : str

    content : str

# Update note

class NoteUpdate(BaseModel):
    title : str

    content : str

class NoteResponce(BaseModel):
    id : int
    title : str
    content : str
    uploads : list[UploadResoponce] = []

    class Config:
        from_attribute = True