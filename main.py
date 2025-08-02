from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from api import auth, users, admin, papers, feedback
from config import settings
from core.database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Hashedin Research Platform",
    description="A comprehensive platform for research paper management with points-based system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for uploaded papers
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(papers.router)
app.include_router(feedback.router)

@app.get("/")
def root():
    return {"message": "Welcome to Hashedin Research Platform API"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0"}
