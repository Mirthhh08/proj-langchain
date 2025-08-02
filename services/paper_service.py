from datetime import datetime
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import select, and_, or_
from fastapi import UploadFile
from models.paper import Paper
from schemas.paper import PaperCreate, PaperFilter
from utils.file_handler import save_upload_file
from utils.pagination import paginate_query
from core.exceptions import NotFoundException, BadRequestException
from services.vector_service import generate_embedding, query_similar_papers

async def create_paper(db: Session, paper_in: PaperCreate, file: UploadFile, uploader_id: int):
    # Validate publication date (already validated in schema)
    # Save file
    file_path, file_size = await save_upload_file(file, "pdfs")

    # Create paper entry
    paper = Paper(
        title=paper_in.title,
        abstract=paper_in.abstract,
        journal=paper_in.journal,
        publication_date=datetime.strptime(paper_in.publication_date, "%Y-%m-%d"),
        keywords=paper_in.keywords,
        license_type=paper_in.license_type,
        file_path=file_path,
        file_size=file_size,
        uploaded_by=uploader_id,
    )

    # Embedding generation
    paper.embedding = generate_embedding(paper.abstract)

    # Add authors later via relationship handling
    db.add(paper)
    db.commit()
    db.refresh(paper)
    return paper

def get_paper_by_id(db: Session, paper_id: int) -> Paper:
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise NotFoundException("Paper not found")
    return paper

def get_papers(db: Session, filters: PaperFilter, skip: int, limit: int):
    query = select(Paper)
    if filters.title:
        query = query.where(Paper.title.ilike(f"%{filters.title}%"))
    if filters.author:
        query = query.where(Paper.authors.any(Paper.title.ilike(f"%{filters.author}%")))
    if filters.journal:
        query = query.where(Paper.journal.ilike(f"%{filters.journal}%"))
    if filters.date_from:
        query = query.where(Paper.publication_date >= filters.date_from)
    if filters.date_to:
        query = query.where(Paper.publication_date <= filters.date_to)
    if filters.is_official is not None:
        query = query.where(Paper.is_official == filters.is_official)
    
    query = query.order_by(Paper.created_at.desc())
    return paginate_query(db, query, page=skip//limit + 1, size=limit)

def download_paper(file_path: str):
    return {
        "file_path": file_path  # In production, stream file or generate presigned URL
    }

def get_similar_papers(db: Session, paper_id: int, limit: int = 2):
    base_paper = get_paper_by_id(db, paper_id)
    similar_ids = query_similar_papers(db, base_paper.embedding, limit)
    if not similar_ids:
        return []
    papers = db.query(Paper).filter(Paper.id.in_(similar_ids)).all()
    return papers
