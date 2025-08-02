from typing import List
from pgvector.sqlalchemy import Vector
from sqlalchemy.orm import Session
from sqlalchemy import select
from models.paper import Paper
from config import settings
import openai

# Dummy embedding generator (replace with real call)

def generate_embedding(text: str) -> List[float]:
    # Replace with OpenAI call or local model
    return [0.0] * 1536  # placeholder vector

def query_similar_papers(db: Session, embedding: List[float], limit: int = 2):
    # Example cosine similarity query using pgvector
    query = (
        select(Paper.id)
        .order_by(Paper.embedding.cosine_distance(embedding))
        .limit(limit)
    )
    results = db.execute(query).scalars().all()
    return results
