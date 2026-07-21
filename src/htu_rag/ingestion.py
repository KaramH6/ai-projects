import os
import pymupdf4llm

def extract_text_from_pdfs(pdf_directory):
    documents = []
    
    if not os.path.exists(pdf_directory):
        print(f"Error: Directory '{pdf_directory}' not found.")
        return documents

    files = os.listdir(pdf_directory)
    pdf_files = [f for f in files if f.lower().endswith('.pdf')]
    
    print(f"\n--- Found {len(pdf_files)} PDF files in directory ---")
    
    success_count = 0
    fail_count = 0
    
    for filename in pdf_files:
        file_path = os.path.join(pdf_directory, filename)
        
        try:
            # pymupdf4llm automatically processes native text and applies OCR to scans (still didnt work with the scanned PDFs)
            extracted_text = pymupdf4llm.to_markdown(file_path)
            
            if extracted_text and isinstance(extracted_text, str) and extracted_text.strip():
                documents.append({
                    "source": filename,
                    "text": extracted_text
                })
                success_count += 1
                print(f"[SUCCESS] Extracted: {filename}")
            else:
                fail_count += 1
                print(f"[WARNING] File yielded no text: {filename}")
                
        except Exception as e:
            fail_count += 1
            print(f"[ERROR] Failed to read '{filename}' due to: {str(e)}")
            
    print(f"\n--- Ingestion Complete ---")
    print(f"Successfully loaded: {success_count} files")
    print(f"Failed/Skipped: {fail_count} files\n")
    return documents

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    target_directory = os.path.join(current_dir, "..", "..", "htu_pdfs")
    extract_text_from_pdfs(target_directory)