from typing import Optional, List
from datetime import datetime, date
from pydantic import BaseModel, Field, validator
from schemas.user import UserResponse

class PaperBase(BaseModel):
    title: str = Field(..., min_length=5, max_length=500)
    abstract: str = Field(..., min_length=50, max_length=5000)
    journal: Optional[str] = Field(None, max_length=200)
    keywords: Optional[str] = Field(None, max_length=1000, description="Comma-separated keywords")
    license_type: Optional[str] = Field(None, max_length=100)
    citations: Optional[int] = Field(0, ge=0)

class PaperCreate(PaperBase):
    authors: str = Field(..., description="Comma-separated list of author user IDs")
    publication_date: str = Field(..., description="Publication date in YYYY-MM-DD format")
    
    @validator('publication_date')
    def validate_publication_date(cls, v):
        try:
            pub_date = datetime.strptime(v, '%Y-%m-%d').date()
            if pub_date > date.today():
                raise ValueError('Publication date cannot be in the future')
            return v
        except ValueError as e:
            if 'does not match format' in str(e):
                raise ValueError('Publication date must be in YYYY-MM-DD format')
            raise e
    
    @validator('authors')
    def validate_authors(cls, v):
        if not v.strip():
            raise ValueError('At least one author is required')
        try:
            author_ids = [int(id.strip()) for id in v.split(',') if id.strip()]
            if not author_ids:
                raise ValueError('At least one valid author ID is required')
            return v
        except ValueError as e:
            if 'invalid literal' in str(e):
                raise ValueError('Author IDs must be valid integers')
            raise e

class PaperUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=5, max_length=500)
    abstract: Optional[str] = Field(None, min_length=50, max_length=5000)
    journal: Optional[str] = Field(None, max_length=200)
    keywords: Optional[str] = Field(None, max_length=1000)
    license_type: Optional[str] = Field(None, max_length=100)
    citations: Optional[int] = Field(None, ge=0)

class PaperResponse(PaperBase):
    id: int
    publication_date: Optional[datetime]
    file_path: str
    file_size: Optional[int]
    is_official: bool
    created_at: datetime
    updated_at: Optional[datetime]
    uploaded_by: int
    authors: List[UserResponse] = []
    uploader: Optional[UserResponse] = None
    
    class Config:
        from_attributes = True

class PaperListResponse(BaseModel):
    id: int
    title: str
    abstract: str
    journal: Optional[str]
    publication_date: Optional[datetime]
    citations: int
    is_official: bool
    created_at: datetime
    authors: List[str] = []  # Just author names for list view
    
    class Config:
        from_attributes = True

class PaperFilter(BaseModel):
    title: Optional[str] = Field(None, description="Filter by title (partial match)")
    author: Optional[str] = Field(None, description="Filter by author name (partial match)")
    journal: Optional[str] = Field(None, description="Filter by journal name (partial match)")
    keywords: Optional[str] = Field(None, description="Filter by keywords (partial match)")
    date_from: Optional[str] = Field(None, description="Filter papers from date (YYYY-MM-DD)")
    date_to: Optional[str] = Field(None, description="Filter papers to date (YYYY-MM-DD)")
    is_official: Optional[bool] = Field(None, description="Filter by official papers only")
    
    @validator('date_from', 'date_to')
    def validate_dates(cls, v):
        if v:
            try:
                datetime.strptime(v, '%Y-%m-%d')
                return v
            except ValueError:
                raise ValueError('Date must be in YYYY-MM-DD format')
        return v

class PaperDownloadResponse(BaseModel):
    message: str
    download_url: str
    points_deducted: int
    remaining_points: int

class SimilarPapersResponse(BaseModel):
    papers: List[PaperResponse]
    similarity_scores: Optional[List[float]] = None
