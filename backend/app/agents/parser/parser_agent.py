"""Parser agent — orchestrates file extraction, layout analysis, and field extraction."""

from typing import Any

from app.agents.base.agent_context import AgentContext
from app.agents.base.agent_result import AgentResult
from app.agents.base.base_agent import BaseAgent
from app.agents.parser.docx_parser import DocxParser
from app.agents.parser.extraction import FieldExtractor
from app.agents.parser.pdf_parser import PDFParser
from app.agents.parser.section_detector import SectionDetector
from app.agents.parser.text_parser import TextParser


class ParserAgent(BaseAgent):
    name = "parser_agent"

    def __init__(self, context: AgentContext) -> None:
        super().__init__(context)
        self._section_detector = SectionDetector()
        self._extractor = FieldExtractor(settings=context.settings)

    async def run(self, **kwargs: Any) -> AgentResult:
        """Parse a resume file into structured data."""
        file_path = str(kwargs["file_path"])
        file_type = str(kwargs["file_type"])

        # 1. Extract raw text based on file type
        raw_text: str
        if file_type == "pdf":
            raw_text = await PDFParser.extract(file_path)
        elif file_type == "docx":
            raw_text = await DocxParser.extract(file_path)
        else:
            raw_text = await TextParser.extract(file_path)

        # 2. Detect sections
        sections = self._section_detector.detect(raw_text)

        # 3. LLM-based field extraction
        parsed = await self._extractor.extract(raw_text, sections)

        return AgentResult(
            success=True,
            data={"parsed_resume": parsed, "raw_text": raw_text},
            metadata={"file_type": file_type, "section_count": len(sections)},
        )
