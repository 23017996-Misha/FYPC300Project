from pdf2image import convert_from_path
import os
import tempfile
import time
from pathlib import Path
import shutil

# Define constants
POPPLER_PATH = r"C:\\Release-24.08.0-0\\poppler-24.08.0\\Library\\bin"
DPI = 300
TEMP_WAIT = 1.0  # Increased wait time

def process_and_save_pdf(pdf_path: str, output_dir: str) -> bool:
    """Process PDF and save images in one operation to better manage temp files"""
    if not Path(pdf_path).exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    # Create temp directory
    temp_dir = tempfile.mkdtemp()
    success = False

    try:
        # Convert PDF to images
        pages = convert_from_path(
            pdf_path,
            dpi=DPI,
            poppler_path=POPPLER_PATH,
            fmt='png'
        )
        print(f"✅ Successfully extracted {len(pages)} pages")

        # Save images
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        for i, page in enumerate(pages, 1):
            image_path = output_path / f"page_{i}.png"
            page.save(str(image_path), 'PNG')
        
        success = True
        return success

    except Exception as e:
        print(f"❌ Error processing PDF: {str(e)}")
        return False

    finally:
        # Clean up temp directory
        time.sleep(TEMP_WAIT)  # Wait before cleanup
        try:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir, ignore_errors=True)
        except Exception as e:
            print(f"⚠️ Warning: Could not clean up temp files: {e}")

def main():
    """Main function to run the PDF processing."""
    pdf_path = r"C:\Y3 SEM 1\TESTING\2024-06-20 HDFC Forex.pdf"
    output_dir = r"C:\Y3 SEM 1\TESTING\output"
    
    try:
        if process_and_save_pdf(pdf_path, output_dir):
            print(f"✅ Images saved to {output_dir}")
        else:
            print("❌ Failed to process PDF")
            
    except FileNotFoundError as e:
        print(f"❌ File error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()