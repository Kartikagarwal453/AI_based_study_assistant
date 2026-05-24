"""
Document processing module with OCR support for scanned PDFs
"""
import os
from pathlib import Path
from typing import List, Dict, Any
from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
    Docx2txtLoader
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import config

class DocumentProcessor:
    """Handles loading and processing of various document formats with OCR support"""
    
    def __init__(self, chunk_size: int = config.CHUNK_SIZE, 
                 chunk_overlap: int = config.CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def detect_file_type(self, file_path: str) -> str:
        """Detect file type from extension"""
        extension = Path(file_path).suffix.lower()
        return extension
    
    def _load_pdf_with_ocr(self, file_path: str, metadata: Dict[str, Any] = None) -> List[Document]:
        """
        Load a scanned PDF using OCR
        
        Args:
            file_path: Path to the PDF
            metadata: Additional metadata
            
        Returns:
            List of Document objects with OCR'd text
        """
        try:
            from pdf2image import convert_from_path
            import pytesseract
            
            # Set Tesseract path for Windows
            if os.name == 'nt':
                tesseract_paths = [
                    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
                    r'C:\ProgramData\chocolatey\bin\tesseract.exe'
                ]
                for path in tesseract_paths:
                    if os.path.exists(path):
                        pytesseract.pytesseract.tesseract_cmd = path
                        break
            
            print(f"Converting PDF to images for OCR...")
            # Use lower DPI for faster processing
            images = convert_from_path(file_path, dpi=150)
            
            documents = []
            total_pages = len(images)
            
            for i, image in enumerate(images, 1):
                if i % 10 == 0:  # Progress update every 10 pages
                    print(f"OCR progress: {i}/{total_pages} pages...")
                
                text = pytesseract.image_to_string(image)
                
                if text.strip():  # Only add pages with text
                    doc_metadata = {
                        'source': file_path,
                        'page': i,
                        'source_file': Path(file_path).name,
                        'file_type': '.pdf'
                    }
                    if metadata:
                        doc_metadata.update(metadata)
                    
                    doc = Document(
                        page_content=text,
                        metadata=doc_metadata
                    )
                    documents.append(doc)
            
            print(f"OCR complete: {len(documents)}/{total_pages} pages with text")
            return documents
            
        except ImportError as e:
            print(f"OCR libraries not installed: {e}")
            print("Install with: pip install pdf2image pytesseract")
            return []
        except Exception as e:
            print(f"OCR error: {e}")
            return []
    
    def load_document(self, file_path: str, metadata: Dict[str, Any] = None) -> List[Document]:
        """
        Load a document based on its file type with OCR fallback for scanned PDFs
        
        Args:
            file_path: Path to the document
            metadata: Additional metadata to attach to the document
        
        Returns:
            List of Document objects
        """
        file_type = self.detect_file_type(file_path)
        
        try:
            if file_type == ".txt":
                loader = TextLoader(file_path, encoding="utf-8")
                documents = loader.load()
                
            elif file_type == ".pdf":
                # Try regular PDF loading first
                loader = PyPDFLoader(file_path)
                documents = loader.load()
                
                # Check if we got any text (detect scanned PDFs)
                total_text = sum(len(doc.page_content) for doc in documents)
                
                if total_text < 100:  # Likely a scanned PDF
                    print(f"Detected scanned PDF ({total_text} chars), using OCR...")
                    return self._load_pdf_with_ocr(file_path, metadata)
                
            elif file_type == ".docx":
                loader = Docx2txtLoader(file_path)
                documents = loader.load()
                
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            # Add metadata to all documents
            if metadata:
                for doc in documents:
                    doc.metadata.update(metadata)
            
            # Add source file info
            for doc in documents:
                doc.metadata["source_file"] = Path(file_path).name
                doc.metadata["file_type"] = file_type
            
            return documents
            
        except Exception as e:
            print(f"Error loading {file_path}: {str(e)}")
            raise
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split documents into chunks
        
        Args:
            documents: List of Document objects
        
        Returns:
            List of chunked Document objects
        """
        return self.text_splitter.split_documents(documents)
    
    def process_multiple_files(self, file_paths: List[str], metadata_list: List[Dict[str, Any]] = None) -> List[Document]:
    
        all_chunks = []
    
        for i, file_path in enumerate(file_paths):
            metadata = metadata_list[i] if metadata_list and i < len(metadata_list) else None
            chunks = self.process_file(file_path, metadata)
            all_chunks.extend(chunks)
    
        return all_chunks

    
    def process_file(self, file_path: str, metadata: Dict[str, Any] = None) -> List[Document]:
        """
        Complete processing pipeline: load and split
        
        Args:
            file_path: Path to the document
            metadata: Additional metadata (subject, topic, difficulty, etc.)
        
        Returns:
            List of processed Document chunks
        """
        documents = self.load_document(file_path, metadata)
        chunks = self.split_documents(documents)
        
        print(f"✓ Processed {Path(file_path).name}: {len(chunks)} chunks created")
        return chunks


def validate_file(file_path: str) -> bool:
    """
    Validate if file exists and is supported
    
    Args:
        file_path: Path to file
    
    Returns:
        True if valid, False otherwise
    """
    if not os.path.exists(file_path):
        print(f"✗ File not found: {file_path}")
        return False
    
    extension = Path(file_path).suffix.lower()
    if extension not in config.SUPPORTED_FORMATS:
        print(f"✗ Unsupported format: {extension}")
        print(f"  Supported formats: {', '.join(config.SUPPORTED_FORMATS)}")
        return False
    
    return True
