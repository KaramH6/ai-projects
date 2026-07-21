import os
import chromadb
from sentence_transformers import SentenceTransformer

from .ingestion import extract_text_from_pdfs
from .chunking import recursive_chunk

def build_vector_database():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    target_directory = os.path.join(current_dir, "..", "..", "htu_pdfs")
    db_path = os.path.join(current_dir, "..", "..", "chroma_db")
    
    print("Extracting PDFs...")
    raw_documents = extract_text_from_pdfs(target_directory)
    
    print("Chunking text...")
    all_chunks = []
    for doc in raw_documents:
        chunks = recursive_chunk(doc['text'], max_size=500, overlap=50)
        for i, text in enumerate(chunks):
            all_chunks.append({
                "text": text,
                "metadata": {"source": doc['source'], "chunk_index": i},
                "id": f"{doc['source']}_chunk_{i}"
            })
            
    print("Loading multilingual embedding model...")
    #  Multi lingual transformer
    model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
    
    print("Connecting to ChromaDB...")
    client = chromadb.PersistentClient(path=db_path)
    
    # Creating a brand new collection for the multilingual data
    collection = client.get_or_create_collection(name="htu_policies_multilingual")
    
    print(f"Embedding and storing {len(all_chunks)} chunks. This might take a minute or two...")
    
    batch_size = 100
    for i in range(0, len(all_chunks), batch_size):
        batch = all_chunks[i:i + batch_size]
        
        texts = [item["text"] for item in batch]
        metadatas = [item["metadata"] for item in batch]
        ids = [item["id"] for item in batch]
        
        embeddings = model.encode(texts).tolist()
        
        collection.add(
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
        
    print("Successfully built multilingual vector database")

if __name__ == "__main__":
    build_vector_database()