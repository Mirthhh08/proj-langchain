from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
from core.database import Base

# Association table for many-to-many relationship between papers and authors
paper_authors = Table(
    'paper_authors',
    Base.metadata,
    Column('paper_id', Integer, ForeignKey('papers.id'), primary_key=True),
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True)
)

class Paper(Base):
    __tablename__ = "papers"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    abstract = Column(Text)
    keywords = Column(String)  # JSON string
    journal = Column(String)
    publication_date = Column(DateTime)
    citations = Column(Integer, default=0)
    license_type = Column(String)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer)
    is_official = Column(Boolean, default=False)  # True for admin uploads
    embedding = Column(Vector(1536))  # OpenAI embedding dimension
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    
    # Relationships
    authors = relationship("User", secondary=paper_authors, back_populates="papers_authored")
    feedbacks = relationship("Feedback", back_populates="paper")
    uploader = relationship("User", foreign_keys=[uploaded_by])

class Feedback(Base):
    __tablename__ = "feedbacks"
    
    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    rating = Column(Integer, nullable=False)  # 1-5 scale
    comment = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    paper = relationship("Paper", back_populates="feedbacks")
    user = relationship("User", back_populates="feedbacks")
