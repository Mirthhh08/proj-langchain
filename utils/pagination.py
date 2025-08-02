from typing import TypeVar, Generic, List, Optional
from math import ceil
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import func, select

T = TypeVar('T')

class PaginationParams(BaseModel):
    page: int = Field(1, ge=1, description="Page number (starts from 1)")
    size: int = Field(10, ge=1, le=100, description="Number of items per page")
    
class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T] = Field(..., description="List of items for current page")
    total: int = Field(..., description="Total number of items")
    page: int = Field(..., description="Current page number")
    size: int = Field(..., description="Items per page")
    pages: int = Field(..., description="Total number of pages")
    has_next: bool = Field(..., description="Whether there is a next page")
    has_prev: bool = Field(..., description="Whether there is a previous page")
    next_page: Optional[int] = Field(None, description="Next page number if available")
    prev_page: Optional[int] = Field(None, description="Previous page number if available")

def paginate_query(
    session: Session,
    query,
    page: int = 1,
    size: int = 10,
    max_size: int = 100
) -> PaginatedResponse:
    """
    Paginate a SQLAlchemy query
    
    Args:
        session: Database session
        query: SQLAlchemy query object
        page: Page number (1-indexed)
        size: Items per page
        max_size: Maximum allowed page size
    
    Returns:
        PaginatedResponse with paginated data
    """
    # Validate and sanitize inputs
    page = max(1, page)
    size = min(max(1, size), max_size)
    
    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = session.execute(count_query).scalar() or 0
    
    # Calculate pagination values
    pages = ceil(total / size) if total > 0 else 1
    page = min(page, pages)  # Ensure page doesn't exceed max pages
    
    offset = (page - 1) * size
    
    # Get paginated items
    items_query = query.offset(offset).limit(size)
    items = session.execute(items_query).scalars().all()
    
    # Calculate navigation flags
    has_next = page < pages
    has_prev = page > 1
    next_page = page + 1 if has_next else None
    prev_page = page - 1 if has_prev else None
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=pages,
        has_next=has_next,
        has_prev=has_prev,
        next_page=next_page,
        prev_page=prev_page
    )

def create_pagination_params(page: int = 1, size: int = 10) -> PaginationParams:
    """Create pagination parameters with validation"""
    return PaginationParams(page=max(1, page), size=min(max(1, size), 100))

class FilterParams(BaseModel):
    """Base class for filter parameters"""
    search: Optional[str] = Field(None, description="General search term")
    sort_by: Optional[str] = Field(None, description="Field to sort by")
    sort_order: Optional[str] = Field("asc", pattern="^(asc|desc)$", description="Sort order")
    
    def apply_filters(self, query):
        """Override this method in subclasses to apply specific filters"""
        return query
    
    def apply_sorting(self, query, model_class):
        """Apply sorting to query if sort parameters are provided"""
        if self.sort_by and hasattr(model_class, self.sort_by):
            sort_column = getattr(model_class, self.sort_by)
            if self.sort_order == "desc":
                query = query.order_by(sort_column.desc())
            else:
                query = query.order_by(sort_column.asc())
        return query
