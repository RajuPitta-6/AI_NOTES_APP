from sqlalchemy import Column, String, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship

from database.connection import Base

class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    stored_filename = Column(String, nullable=False)
   
    filepath  = Column(String, nullable=False)
    content_type  = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    extracted_text = Column(Text, nullable=True)
    note_id = Column(Integer, ForeignKey("notes.id"))

    # Realationship back to note
    note = relationship("Note", back_populates="uploads")