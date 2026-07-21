import os
import chromadb
from sentence_transformers import SentenceTransformer

def retrieve_context(query, top_k=3):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(current_dir, "..", "..", "chroma_db")
    
    # Must match the model used to build the database
    model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
    
    client = chromadb.PersistentClient(path=db_path)
    # collection name
    collection = client.get_collection(name="htu_policies_multilingual")
    
    query_embedding = model.encode([query]).tolist()
    
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k
    )
    
    retrieved_chunks = []
    
    # Pylance extraction without errors (zahagni)
    docs = results.get('documents')
    metadatas = results.get('metadatas')
    distances = results.get('distances')
    
    if not docs or not docs[0]:
        return retrieved_chunks
        
    for index, text in enumerate(docs[0]):
        meta = metadatas[0][index] if metadatas and metadatas[0] else {}
        dist = distances[0][index] if distances and distances[0] else None
        
        retrieved_chunks.append({
            "text": text,
            "source": meta.get('source', 'Unknown Document'),
            "distance": dist
        })
        
    return retrieved_chunks

if __name__ == "__main__":
    # Test an English query against the Arabic database
    test_query = "What are the conditions for the artistic excellence scholarship?"
    print(f"Searching for: {test_query}\n")
    
    matches = retrieve_context(test_query)
    
    for match in matches:
        print(f"--- MATCH (Source: {match['source']} | Distance: {match['distance']}) ---")
        print(match['text'])
        print("\n" + "="*50 + "\n")