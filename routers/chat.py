from fastapi import APIRouter, Depends
from sqlalchemy.orm import session
from database.session import get_db
from models.upload_model import Upload
from schemas.chat_schema import ChatRequest
from models.chunk_model import Chunk
from services.geminiai_services import generate_answer




router = APIRouter(prefix= "/chat", tags=["Chat"])


@router.post("/")
async def ask_question(request : ChatRequest, db:session = Depends(get_db)):
    uploads = db.query(Upload).all()
    query = request.question.lower()
    best_match = None
    best_score = 0
    
    for upload in uploads:
        if not upload.extracted_text:
            continue
        
        question = request.question.lower()
        question_words = question.split()
        chunks = db.query(Chunk).all()
        best_match = None
        
        for chunk in chunks:
            
            chunk_text = chunk.content.lower()
            score = 0
            for word in question_words:
                if word in chunk_text:
                    ai_answer = generate_answer(question=question, context=chunk_text)
                    return{
                    "Question" : question,
                    "Answer" : ai_answer
            }
    return{
            "Question" : request.question,
                "Answer" : "No relevent answer"
            }
        
        