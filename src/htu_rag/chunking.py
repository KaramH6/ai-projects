import os
# Import extraction function from the ingestion file
from .ingestion import extract_text_from_pdfs

def recursive_chunk(text, max_size=500, overlap=50):
    if len(text) <= max_size:
        return [text]

    if "\n\n" in text:
        separator = "\n\n"
    elif "\n" in text:
        separator = "\n"
    elif " " in text:
        separator = " "
    else:
        separator = ""

    if separator:
        splits = text.split(separator)
    else:
        return [text[i:i+max_size] for i in range(0, len(text), max_size - overlap)]

    chunks = []
    current_chunk = ""

    for split in splits:
        if len(current_chunk) + len(separator) + len(split) <= max_size:
            current_chunk += separator + split if current_chunk else split
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            
            overlap_text = current_chunk[-overlap:] if overlap > 0 and current_chunk else ""
            current_chunk = overlap_text + separator + split if overlap_text else split

    if current_chunk:
        chunks.append(current_chunk.strip())

    return chunks

if __name__ == "__main__":
    # Point to PDFs folder
    current_dir = os.path.dirname(os.path.abspath(__file__))
    target_directory = os.path.join(current_dir, "..", "..", "htu_pdfs")
    
    # Run the ingestion function
    print("Extracting text from PDFs...")
    raw_documents = extract_text_from_pdfs(target_directory)
    
    # Process the text through the chunker
    all_chunks = []
    print("Chunking documents...")
    
    for doc in raw_documents:
        document_chunks = recursive_chunk(doc['text'], max_size=500, overlap=50)
        
        # Save the chunks along with their metadata tracking
        for i, chunk_text in enumerate(document_chunks):
            all_chunks.append({
                "text": chunk_text,
                "metadata": {
                    "source": doc['source'],
                    "chunk_index": i
                }
            })
            
    print(f"Successfully created {len(all_chunks)} total chunks.")
    
    # Print a test sample
    print(f"\n--- SAMPLE CHUNK FROM {all_chunks[0]['metadata']['source']} ---")
    print(all_chunks[0]['text'])