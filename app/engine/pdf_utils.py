import fitz  # PyMuPDF
import os
from PIL import Image
from app.config import settings

def convert_pdf_to_images(pdf_path: str) -> list[str]:
    """Converts a multi-page PDF into PNG images stored in temp directory."""
    doc = fitz.open(pdf_path)
    image_paths = []
    
    for page_index in range(len(doc)):
        page = doc[page_index]
        pix = page.get_pixmap(dpi=150)
        output_filename = os.path.join(settings.TEMP_DIR, f"page_{page_index}.png")
        pix.save(output_filename)
        image_paths.append(output_filename)
        
    return image_paths

def reconstruct_pdf_from_images(image_paths: list[str], output_pdf_path: str) -> str:
    """Combines processed PNG image pages back into a single PDF file."""
    images = [Image.open(img_path).convert("RGB") for img_path in image_paths]
    if images:
        images[0].save(output_pdf_path, save_all=True, append_images=images[1:])
    return output_pdf_path