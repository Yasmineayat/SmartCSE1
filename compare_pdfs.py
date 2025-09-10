import os
import json
from pathlib import Path
from typing import Set, Dict, Any

def extract_pdf_from_metier(file_path: str) -> Set[str]:
    """Extract unique PDF filenames from metier.txt"""
    pdfs = set()
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            # Skip header
            next(f, None)
            for line in f:
                # Assuming the PDF name is the first column
                pdf_name = line.strip().split(';')[0].strip()
                if pdf_name and pdf_name.lower().endswith('.pdf'):
                    pdfs.add(pdf_name)
    except FileNotFoundError:
        print(f"Error: {file_path} not found. Please create this file first.")
    return pdfs

def extract_pdf_from_chemin(file_path: str) -> Set[str]:
    """Extract unique PDF filenames from chemin.txt"""
    pdfs = set()
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                # Get last part of path as filename
                full_path = line.strip()
                if full_path:
                    filename = os.path.basename(full_path)
                    if filename.lower().endswith('.pdf'):
                        pdfs.add(filename)
    except FileNotFoundError:
        print(f"Error: {file_path} not found. Please create this file first.")
    return pdfs
def generate_report(metier_pdfs: Set[str], chemin_pdfs: Set[str]) -> Dict[str, Any]:
    """Generate a report comparing PDFs from both sources"""
    missing = metier_pdfs - chemin_pdfs
    extra = chemin_pdfs - metier_pdfs
    
    return {
        "expected_files": sorted(list(metier_pdfs)),
        "present_files": sorted(list(chemin_pdfs & metier_pdfs)),
        "missing_files": sorted(list(missing)),
        "extra_files": sorted(list(extra)),
        "summary": {
            "total_expected": len(metier_pdfs),
            "total_present": len(chemin_pdfs & metier_pdfs),
            "total_missing": len(missing),
            "total_extra": len(extra)
        }
    }

def main():
    # Create data directory if it doesn't exist
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    
    metier_path = data_dir / "metier.txt"
    chemin_path = data_dir / "chemin.txt"
    output_path = data_dir / "recap.json"
    
    print(f"Looking for input files in: {data_dir.absolute()}")
    print("Please ensure both 'metier.txt' and 'chemin.txt' exist in this directory.")
    
    # Extract PDFs from both sources
    metier_pdfs = extract_pdf_from_metier(str(metier_path))
    chemin_pdfs = extract_pdf_from_chemin(str(chemin_path))
    
    if not metier_pdfs and not chemin_pdfs:
        print("No PDFs found in either file. Please check your input files.")
        return
    
    # Generate and save report
    report = generate_report(metier_pdfs, chemin_pdfs)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\nReport generated: {output_path.absolute()}")
    print("\nSummary:")
    print(f"- Expected PDFs: {len(metier_pdfs)}")
    print(f"- Present PDFs: {report['summary']['total_present']}")
    print(f"- Missing PDFs: {report['summary']['total_missing']}")
    print(f"- Extra PDFs: {report['summary']['total_extra']}")

if __name__ == "__main__":
    main()
