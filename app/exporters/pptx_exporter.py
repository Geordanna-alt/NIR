from pathlib import Path

from pptx import Presentation
from pydantic import BaseModel


class PptxExporter:
    def export(self, slides_data: list[BaseModel], output_path: Path) -> Path:
        prs = Presentation()

        for slide_data in slides_data:
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            title = slide.shapes.title
            content = slide.placeholders[1]

            if title:
                title.text = getattr(slide_data, "title", "")
            if content:
                content.text = getattr(slide_data, "content", "")

        prs.save(str(output_path))
        return output_path
