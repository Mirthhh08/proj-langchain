import os
import uuid
import hashlib
import mimetypes
from typing import Optional, Tuple, List
from pathlib import Path
from fastapi import UploadFile, HTTPException
from config import settings
import aiofiles
import logging

logger = logging.getLogger(__name__)

class FileHandler:
    def __init__(self):
        self.upload_path = Path(settings.upload_path)
        self.max_file_size = settings.max_upload_size
        self.allowed_extensions = settings.allowed_extensions
        
        # Create upload directory if it doesn't exist
        self.upload_path.mkdir(parents=True, exist_ok=True)
    
    def validate_file(self, file: UploadFile) -> Tuple[bool, Optional[str]]:
        """
        Validate uploaded file
        
        Returns:
            Tuple[bool, Optional[str]]: (is_valid, error_message)
        """
        # Check file size
        if hasattr(file, 'size') and file.size:
            if file.size > self.max_file_size:
                return False, f"File size exceeds maximum allowed size of {self.max_file_size} bytes"
        
        # Check file extension
        if file.filename:
            file_extension = Path(file.filename).suffix.lower().lstrip('.')
            if file_extension not in [ext.lower() for ext in self.allowed_extensions]:
                return False, f"File type '{file_extension}' not allowed. Allowed types: {', '.join(self.allowed_extensions)}"
        else:
            return False, "File must have a filename"
        
        # Check MIME type
        content_type = file.content_type
        if content_type:
            allowed_mime_types = [
                'application/pdf',
                'application/msword',
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            ]
            if content_type not in allowed_mime_types:
                return False, f"MIME type '{content_type}' not allowed"
        
        return True, None
    
    def generate_unique_filename(self, original_filename: str) -> str:
        """Generate a unique filename while preserving the original extension"""
        file_path = Path(original_filename)
        extension = file_path.suffix.lower()
        unique_id = str(uuid.uuid4())
        return f"{unique_id}{extension}"
    
    async def save_file(self, file: UploadFile, subdirectory: str = "") -> Tuple[str, int]:
        """
        Save uploaded file to disk
        
        Args:
            file: FastAPI UploadFile object
            subdirectory: Optional subdirectory within upload path
        
        Returns:
            Tuple[str, int]: (file_path, file_size)
        """
        # Validate file
        is_valid, error_message = self.validate_file(file)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_message)
        
        # Create subdirectory if specified
        save_directory = self.upload_path
        if subdirectory:
            save_directory = save_directory / subdirectory
            save_directory.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        unique_filename = self.generate_unique_filename(file.filename)
        file_path = save_directory / unique_filename
        
        try:
            # Save file asynchronously
            file_size = 0
            async with aiofiles.open(file_path, 'wb') as f:
                while chunk := await file.read(8192):  # Read in 8KB chunks
                    file_size += len(chunk)
                    await f.write(chunk)
            
            logger.info(f"File saved successfully: {file_path}")
            return str(file_path), file_size
            
        except Exception as e:
            # Clean up file if save failed
            if file_path.exists():
                file_path.unlink()
            logger.error(f"Failed to save file: {e}")
            raise HTTPException(status_code=500, detail="Failed to save file")
    
    def delete_file(self, file_path: str) -> bool:
        """Delete a file from disk"""
        try:
            path = Path(file_path)
            if path.exists() and path.is_file():
                path.unlink()
                logger.info(f"File deleted successfully: {file_path}")
                return True
            else:
                logger.warning(f"File not found for deletion: {file_path}")
                return False
        except Exception as e:
            logger.error(f"Failed to delete file {file_path}: {e}")
            return False
    
    def get_file_info(self, file_path: str) -> Optional[dict]:
        """Get information about a file"""
        try:
            path = Path(file_path)
            if not path.exists():
                return None
            
            stat = path.stat()
            mime_type, _ = mimetypes.guess_type(str(path))
            
            return {
                'filename': path.name,
                'size': stat.st_size,
                'mime_type': mime_type,
                'created_at': stat.st_ctime,
                'modified_at': stat.st_mtime,
                'extension': path.suffix.lower()
            }
        except Exception as e:
            logger.error(f"Failed to get file info for {file_path}: {e}")
            return None
    
    def calculate_file_hash(self, file_path: str) -> Optional[str]:
        """Calculate SHA-256 hash of a file"""
        try:
            path = Path(file_path)
            if not path.exists():
                return None
            
            sha256_hash = hashlib.sha256()
            with open(path, 'rb') as f:
                for chunk in iter(lambda: f.read(8192), b""):
                    sha256_hash.update(chunk)
            
            return sha256_hash.hexdigest()
        except Exception as e:
            logger.error(f"Failed to calculate hash for {file_path}: {e}")
            return None
    
    def list_files(self, subdirectory: str = "", pattern: str = "*") -> List[dict]:
        """List files in upload directory"""
        try:
            search_directory = self.upload_path
            if subdirectory:
                search_directory = search_directory / subdirectory
            
            if not search_directory.exists():
                return []
            
            files = []
            for file_path in search_directory.glob(pattern):
                if file_path.is_file():
                    file_info = self.get_file_info(str(file_path))
                    if file_info:
                        file_info['path'] = str(file_path)
                        files.append(file_info)
            
            return files
        except Exception as e:
            logger.error(f"Failed to list files: {e}")
            return []

# Create file handler instance
file_handler = FileHandler()

# Convenience functions
async def save_upload_file(file: UploadFile, subdirectory: str = "") -> Tuple[str, int]:
    """Save an uploaded file"""
    return await file_handler.save_file(file, subdirectory)

def validate_upload_file(file: UploadFile) -> Tuple[bool, Optional[str]]:
    """Validate an uploaded file"""
    return file_handler.validate_file(file)

def delete_uploaded_file(file_path: str) -> bool:
    """Delete an uploaded file"""
    return file_handler.delete_file(file_path)

def get_upload_file_info(file_path: str) -> Optional[dict]:
    """Get information about an uploaded file"""
    return file_handler.get_file_info(file_path)
