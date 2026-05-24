from pathlib import Path

from docx import Document
from pydantic import BaseModel


class DocxExporter:
    def export(self, data: BaseModel, output_path: Path) -> Path:
        doc = Document()
        doc.add_heading("Рабочая программа дисциплины", level=0)

        for field_name, field_value in data.model_dump().items():
            doc.add_heading(field_name, level=2)
            if isinstance(field_value, list):
                for item in field_value:
                    doc.add_paragraph(str(item), style="List Bullet")
            else:
                doc.add_paragraph(str(field_value))

        doc.save(str(output_path))
        return output_path
