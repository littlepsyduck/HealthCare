import os
from pypdf import PdfReader

def extract_toc(pdf_path):
    try:
        reader = PdfReader(pdf_path)
        print(f"--- Extracting info from {os.path.basename(pdf_path)} ---")
        print(f"Total pages: {len(reader.pages)}")
        
        # Extract first 15 pages to find TOC and introduction
        text = ""
        for i in range(min(15, len(reader.pages))):
            text += reader.pages[i].extract_text() + "\n"
        
        # Optional: dump to a file so we can read it easily
        output_file = os.path.basename(pdf_path) + "_extract.txt"
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Saved snippet to {output_file}")
            
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")

extract_toc(r"e:\OneDrive\0. Uni\4.2\TKPM\HealthCare\0. Software Requirements 3.3rd Edition.pdf")
extract_toc(r"e:\OneDrive\0. Uni\4.2\TKPM\HealthCare\FROM ANALYSIS TO DESIGN.pdf")
