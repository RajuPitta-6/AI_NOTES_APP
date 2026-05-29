from pydantic import BaseModel

class UploadResoponce(BaseModel):
    id : int
    filename : str
    stored_filename : str
    filepath : str
    content_type :str
    file_type : str
    class Config:
        from_attributes = True