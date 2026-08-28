import os
import pdfplumber
import chromadb
from chromadb.utils import embedding_functions
from app.config import settings

def clean_collection_name(role: str) -> str:
    """Normalizes role name to a valid Chroma collection name."""
    clean_name = "".join([c if c.isalnum() else "-" for c in role.lower()]).strip("-")
    return f"role-{clean_name}"[:63]

def chunk_text(text: str, chunk_size: int = 600, overlap: int = 60) -> list[str]:
    """Splits text into chunks of chunk_size characters with overlap."""
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def ingest_role_kb(role_name: str):
    """Chunks and ingests all PDFs in the folder for a given role into ChromaDB."""
    kb_dir = os.path.abspath(settings.KNOWLEDGE_BASE_DIR)
    role_dir = os.path.join(kb_dir, role_name)
    
    if not os.path.exists(role_dir):
        print(f"Directory {role_dir} does not exist. Skipping.")
        return
        
    pdf_files = [f for f in os.listdir(role_dir) if f.lower().endswith(".pdf")]
    if not pdf_files:
        print(f"No PDFs found in {role_dir}. Skipping.")
        return

    # Connect to ChromaDB
    chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
    embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
    
    collection_name = clean_collection_name(role_name)
    
    # Re-create collection to avoid double-ingestion during testing
    try:
        chroma_client.delete_collection(name=collection_name)
        print(f"Deleted existing Chroma collection: {collection_name}")
    except Exception:
        pass
        
    collection = chroma_client.create_collection(
        name=collection_name,
        embedding_function=embedding_fn
    )
    print(f"Created Chroma collection: {collection_name}")

    chunk_idx_counter = 0
    
    for pdf_file in pdf_files:
        pdf_path = os.path.join(role_dir, pdf_file)
        print(f"Processing: {pdf_file}...")
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, start=1):
                    page_text = page.extract_text()
                    if not page_text or not page_text.strip():
                        continue
                        
                    # Split page into overlapping chunks
                    chunks = chunk_text(page_text)
                    
                    documents = []
                    metadatas = []
                    ids = []
                    
                    for sub_idx, chunk in enumerate(chunks):
                        if not chunk.strip():
                            continue
                            
                        chunk_id = f"{pdf_file}_p{page_num}_c{sub_idx}"
                        documents.append(chunk)
                        metadatas.append({
                            "source": pdf_file,
                            "page": page_num,
                            "role": role_name,
                            "chunk_index": chunk_idx_counter
                        })
                        ids.append(chunk_id)
                        chunk_idx_counter += 1
                        
                    if documents:
                        collection.add(
                            documents=documents,
                            metadatas=metadatas,
                            ids=ids
                        )
                        
            print(f"Successfully ingested {pdf_file}. Total chunks in role: {chunk_idx_counter}")
        except Exception as e:
            print(f"Error processing {pdf_file}: {e}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        # Ingest specific role directory
        target_role = sys.argv[1]
        ingest_role_kb(target_role)
    else:
        # Ingest all available directories
        kb_dir = os.path.abspath(settings.KNOWLEDGE_BASE_DIR)
        if os.path.exists(kb_dir):
            roles = [d for d in os.listdir(kb_dir) if os.path.isdir(os.path.join(kb_dir, d))]
            print(f"Found roles for ingestion: {roles}")
            for r in roles:
                print(f"\n--- Ingesting Role: {r} ---")
                ingest_role_kb(r)
        else:
            print(f"Knowledge base directory {kb_dir} not found. Please create it and seed documents.")
