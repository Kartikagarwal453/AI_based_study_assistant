"""
Enhanced document ingestion script with multi-format support
"""
import os
import sys
from pathlib import Path
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from document_processor import DocumentProcessor, validate_file
import config

def ingest_documents(file_paths: list, metadata_list: list = None):
    """
    Ingest multiple documents into ChromaDB
    
    Args:
        file_paths: List of file paths to ingest
        metadata_list: Optional list of metadata dicts for each file
    """
    print("=" * 60)
    print("🚀 STARTING DOCUMENT INGESTION")
    print("=" * 60)
    
    # Validate all files first
    valid_files = []
    for file_path in file_paths:
        if validate_file(file_path):
            valid_files.append(file_path)
    
    if not valid_files:
        print("\n✗ No valid files to process!")
        return
    
    print(f"\n📁 Processing {len(valid_files)} file(s)...")
    
    # Initialize document processor
    processor = DocumentProcessor(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP
    )
    
    # Process all files
    all_chunks = processor.process_multiple_files(valid_files, metadata_list)
    
    if not all_chunks:
        print("\n✗ No chunks created!")
        return
    
    print(f"\n📊 Total chunks created: {len(all_chunks)}")
    
    # Initialize embedding model
    print(f"\n🔧 Loading embedding model: {config.EMBEDDING_MODEL}")
    embeddings = HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL)
    
    # Create or update vector store
    print(f"\n💾 Creating/updating vector store at: {config.DB_DIR}")
    
    if config.DB_DIR.exists():
        print("   Existing database found - adding new documents...")
        vectorstore = Chroma(
            persist_directory=str(config.DB_DIR),
            embedding_function=embeddings
        )
        vectorstore.add_documents(all_chunks)
    else:
        print("   Creating new database...")
        vectorstore = Chroma.from_documents(
            documents=all_chunks,
            embedding=embeddings,
            persist_directory=str(config.DB_DIR)
        )
    
    print("\n" + "=" * 60)
    print("✅ INGESTION COMPLETE!")
    print("=" * 60)
    print(f"📚 Total documents in database: {vectorstore._collection.count()}")
    print(f"💾 Database location: {config.DB_DIR}")
    print("\n🎯 You can now run the app: streamlit run app.py")
    print("=" * 60)


def ingest_directory(directory_path: str, recursive: bool = False):
    """
    Ingest all supported files from a directory
    
    Args:
        directory_path: Path to directory
        recursive: Whether to search subdirectories
    """
    directory = Path(directory_path)
    
    if not directory.exists():
        print(f"✗ Directory not found: {directory_path}")
        return
    
    # Find all supported files
    file_paths = []
    
    if recursive:
        for ext in config.SUPPORTED_FORMATS:
            file_paths.extend(directory.rglob(f"*{ext}"))
    else:
        for ext in config.SUPPORTED_FORMATS:
            file_paths.extend(directory.glob(f"*{ext}"))
    
    file_paths = [str(f) for f in file_paths]
    
    if not file_paths:
        print(f"✗ No supported files found in {directory_path}")
        print(f"  Supported formats: {', '.join(config.SUPPORTED_FORMATS)}")
        return
    
    print(f"\n📂 Found {len(file_paths)} file(s) in {directory_path}")
    for fp in file_paths:
        print(f"   - {Path(fp).name}")
    
    ingest_documents(file_paths)


def interactive_mode():
    """Interactive mode for ingesting documents"""
    print("\n" + "=" * 60)
    print("📚 INTERACTIVE DOCUMENT INGESTION")
    print("=" * 60)
    
    print("\nOptions:")
    print("1. Ingest a single file")
    print("2. Ingest multiple files")
    print("3. Ingest all files from a directory")
    print("4. Exit")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        file_path = input("Enter file path: ").strip()
        
        # Optional metadata
        add_metadata = input("Add metadata? (y/n): ").strip().lower()
        metadata = None
        
        if add_metadata == 'y':
            subject = input("  Subject (optional): ").strip()
            topic = input("  Topic (optional): ").strip()
            difficulty = input("  Difficulty (Easy/Medium/Hard, optional): ").strip()
            
            metadata = {}
            if subject:
                metadata["subject"] = subject
            if topic:
                metadata["topic"] = topic
            if difficulty:
                metadata["difficulty"] = difficulty
        
        ingest_documents([file_path], [metadata] if metadata else None)
    
    elif choice == "2":
        print("Enter file paths (one per line, empty line to finish):")
        file_paths = []
        while True:
            path = input().strip()
            if not path:
                break
            file_paths.append(path)
        
        if file_paths:
            ingest_documents(file_paths)
        else:
            print("✗ No files provided!")
    
    elif choice == "3":
        dir_path = input("Enter directory path: ").strip()
        recursive = input("Search subdirectories? (y/n): ").strip().lower() == 'y'
        ingest_directory(dir_path, recursive)
    
    elif choice == "4":
        print("Goodbye!")
        return
    
    else:
        print("✗ Invalid choice!")


def main():
    """Main entry point"""
    if len(sys.argv) > 1:
        # Command line mode
        file_paths = sys.argv[1:]
        ingest_documents(file_paths)
    else:
        # Interactive mode
        interactive_mode()


if __name__ == "__main__":
    main()