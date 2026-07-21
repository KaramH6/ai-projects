import os
import chromadb
from dotenv import load_dotenv

load_dotenv()

import arabic_reshaper
from bidi.algorithm import get_display
from openai import OpenAI
from .retrieval import retrieve_context

def print_ar(text):
    try:
        reshaped = arabic_reshaper.reshape(str(text))
        bidi_text = get_display(reshaped)
        print(bidi_text)
    except Exception:
        print(text)

def get_all_document_sources():
    """Dynamically fetches the list of all unique PDF filenames stored in ChromaDB."""
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(current_dir, "..", "..", "chroma_db")
        client = chromadb.PersistentClient(path=db_path)
        collection = client.get_collection(name="htu_policies_multilingual")
        
        # Pull all metadata tags from the database
        all_data = collection.get(include=['metadatas'])
        if all_data and all_data['metadatas']:
            sources = {
                str(meta.get('source'))
                for meta in all_data['metadatas']
                if meta.get('source') is not None
            }
            return sorted(sources)
    except Exception:
        pass
    return []

def generate_answer(query, top_k=6):
    # Pull a wider net of relevant chunks using our retrieval engine
    retrieved_chunks = retrieve_context(query, top_k=top_k)
    
    if not retrieved_chunks:
        return "I could not find any relevant information in the university policies.", []
    
    # Format context and track sources
    context_blocks = []
    sources = set()
    
    for chunk in retrieved_chunks:
        context_blocks.append(f"Source Document: {chunk['source']}\nContent: {chunk['text']}")
        sources.add(chunk['source'])
        
    combined_context = "\n\n--- next chunk ---\n\n".join(context_blocks)
    
    # Get the complete manifest of all 20 files for system awareness
    all_files = get_all_document_sources()
    manifest_str = "\n".join([f"- {file}" for file in all_files]) if all_files else "No document manifest available."
    
    # Initialize OpenAI client using Foundry/DeepSeek environment variables
    client = OpenAI(
        base_url=os.getenv("FOUNDRY_ENDPOINT"),
        api_key=os.getenv("DEEPSEEK_FOUNDRY_API_KEY")
    )
    
    deployment_name = os.getenv("DEEPSEEK_FOUNDRY_DEPLOYMENT")
    if not deployment_name:
        raise ValueError("DEEPSEEK_FOUNDRY_DEPLOYMENT is not set.")
    
    # Construct prompts with the complete file manifest included
    system_prompt = (
        "You are an intelligent AI assistant for Hussein Technical University (HTU). "
        "Your task is to answer user questions regarding university policies using *only* the provided context chunks and document manifest. "
        "Here is the complete list of all policy documents you have access to in your database:\n"
        f"{manifest_str}\n\n"
        "If the user asks what documents you have access to, list them using this manifest. "
        "For policy questions, use the provided context chunks. If the answer cannot be found, explicitly state that you cannot find it. "
        "Always cite the source document name when providing factual details. "
        "Respond in english if the question is in english, and in arabic if the question is in arabic."
    )
    
    user_prompt = f"Context Information:\n{combined_context}\n\nUser Question: {query}"
    
    # Call the model deployment
    response = client.chat.completions.create(
        model=deployment_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=1
    )
    
    answer = response.choices[0].message.content
    return answer, list(sources)

if __name__ == "__main__":
    print("=== HTU Policy RAG System Initialized (Expanded Context Mode) ===")
    print("Type your question in English or Arabic (type 'exit' to quit).\n")
    
    while True:
        try:
            user_query = input("Enter your question: ").strip()
            
            if not user_query:
                continue
            if user_query.lower() in ["exit", "quit", "خروج"]:
                print("Exiting RAG system. Goodbye!")
                break
            
            print("\nSearching policies and generating response...")
            answer, sources = generate_answer(user_query, top_k=6)
            
            print("\n--- AI GENERATED ANSWER ---")
            print_ar(answer)
            
            print("\n--- SOURCES CITED ---")
            for source in sources:
                print_ar(f"- {source}")
                
            print("\n" + "="*60 + "\n")
            
        except KeyboardInterrupt:
            print("\nExiting RAG system. Goodbye!")
            break