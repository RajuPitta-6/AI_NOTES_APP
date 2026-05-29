from sqlalchemy import Text, Integer, Column, ForeignKey
from database.connection import Base


class Chunk(Base):
    __tablename__ = "Chunk"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    upload_id = Column(Integer, ForeignKey("uploads.id"))