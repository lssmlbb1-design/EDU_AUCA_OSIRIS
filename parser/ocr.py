from pathlib import Path
from models.document import Document
class OCRParser:
    async def parse(self, path: Path) -> Document:
        raise NotImplementedError("OCR adapter intentionally left as an extension point; plug in Tesseract or a cloud OCR provider")
