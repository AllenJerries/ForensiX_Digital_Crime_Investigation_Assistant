import os
import pandas as pd
from PIL import Image, ImageEnhance, ImageFilter
import pytesseract

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH


def extract_text_from_file(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()

    try:
        if ext == ".pdf":
            return extract_pdf_text(file_path)
        if ext == ".txt":
            return extract_txt_text(file_path)
        if ext == ".csv":
            return extract_csv_text(file_path)
        if ext in [".png", ".jpg", ".jpeg"]:
            return extract_image_text(file_path)
        return ""
    except Exception as e:
        return f"[Extraction error for {os.path.basename(file_path)}: {e}]"


def extract_pdf_text(file_path: str) -> str:
    try:
        import pdfplumber
        text_parts = []
        with pdfplumber.open(file_path) as pdf:
            for page_no, page in enumerate(pdf.pages, start=1):
                text = page.extract_text() or ""
                if text.strip():
                    text_parts.append(f"\n[Page {page_no}]\n{text}")
        return "\n".join(text_parts)
    except Exception as e:
        return f"[PDF extraction failed: {e}]"


def extract_txt_text(file_path: str) -> str:
    for enc in ["utf-8", "utf-16", "latin-1"]:
        try:
            with open(file_path, "r", encoding=enc) as f:
                return f.read()
        except Exception:
            continue
    return ""


def extract_csv_text(file_path: str) -> str:
    df = pd.read_csv(file_path)
    return df.to_string(index=False)


def preprocess_image_for_ocr(file_path: str):
    image = Image.open(file_path).convert("RGB")
    image = image.resize((image.width * 2, image.height * 2))
    image = image.convert("L")
    image = ImageEnhance.Contrast(image).enhance(1.8)
    image = ImageEnhance.Sharpness(image).enhance(2.0)
    image = image.filter(ImageFilter.MedianFilter(size=3))
    return image


def extract_image_text(file_path: str) -> str:
    try:
        image = preprocess_image_for_ocr(file_path)
        configs = [
            "--oem 3 --psm 6",
            "--oem 3 --psm 11",
            "--oem 3 --psm 12",
        ]

        results = []
        for config in configs:
            try:
                text = pytesseract.image_to_string(image, config=config)
                if text.strip():
                    results.append(text)
            except Exception:
                pass

        combined = "\n".join(results).strip()
        if combined:
            return combined

        return "[OCR returned no readable text. Try a clearer or cropped screenshot.]"
    except Exception as e:
        return f"[OCR unavailable or failed. Check Tesseract path. Error: {e}]"
