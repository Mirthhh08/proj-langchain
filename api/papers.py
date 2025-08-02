from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Form, Query
from sqlalchemy.orm import Session
from core.database import get_db
from core.dependencies import get_current_active_user, require_researcher
from models.user import User
from schemas.paper import PaperCreate, PaperResponse, PaperFilter
from services.paper_service import (
    create_paper, get_papers, get_paper_by_id, 
    download_paper, get_similar_papers
)
from services.points_service import deduct_download_points, award_upload_points

router = APIRouter(prefix="/papers", tags=["papers"])

@router.post("/upload", response_model=PaperResponse, status_code=status.HTTP_201_CREATED)
async def upload_paper(
    title: str = Form(...),
    abstract: str = Form(...),
    authors: str = Form(...),  # Comma-separated user IDs
    publication_date: str = Form(...),
    journal: str = Form(None),
    keywords: str = Form(None),
    license_type: str = Form(None),
    file: UploadFile = File(...),
    current_user: User = Depends(require_researcher),
    db: Session = Depends(get_db)
):
    """Upload a research paper (Researcher/Admin only)"""
    try:
        paper_data = PaperCreate(
            title=title,
            abstract=abstract,
            authors=authors,
            publication_date=publication_date,
            journal=journal,
            keywords=keywords,
            license_type=license_type
        )
        
        paper = await create_paper(db, paper_data, file, current_user.id)
        
        # Award points to authors if uploaded by researcher
        if current_user.role.value == "researcher":
            author_ids = [int(id.strip()) for id in authors.split(",")]
            for author_id in author_ids:
                award_upload_points(db, author_id)
        
        return paper
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=List[PaperResponse])
def get_papers_list(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    title: Optional[str] = Query(None),
    author: Optional[str] = Query(None),
    journal: Optional[str] = Query(None),
    keywords: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get filtered list of papers with pagination"""
    filters = PaperFilter(
        title=title,
        author=author,
        journal=journal,
        keywords=keywords,
        date_from=date_from,
        date_to=date_to
    )
    
    papers = get_papers(db, filters, skip=skip, limit=limit)
    return papers

@router.post("/download/{paper_id}")
def download_paper_endpoint(
    paper_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Download a paper (costs 10 points)"""
    # Check user points
    if not deduct_download_points(db, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Insufficient points. You need at least 10 points to download."
        )
    
    paper = get_paper_by_id(db, paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    
    return download_paper(paper.file_path)

@router.get("/{paper_id}/similar", response_model=List[PaperResponse])
def get_similar_papers_endpoint(
    paper_id: int,
    limit: int = Query(2, ge=1, le=5),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get similar papers using vector similarity"""
    similar_papers = get_similar_papers(db, paper_id, limit)
    return similar_papers
