from __future__ import annotations

import io
import zipfile
from xml.etree import ElementTree as ET


def docx_bytes_to_text(data: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(data)) as docx:
        xml = docx.read("word/document.xml")

    root = ET.fromstring(xml)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs: list[str] = []
    for paragraph in root.findall(".//w:p", ns):
        text = "".join(
            node.text or "" for node in paragraph.findall(".//w:t", ns)
        ).strip()
        if text:
            paragraphs.append(text)
    return "\n".join(paragraphs)
