"""Swappable, deterministic Markdown chunking strategies."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class TextChunk:
    text: str
    heading_path: list[str]


class Chunker(Protocol):
    name: str

    def split(self, text: str) -> list[TextChunk]: ...


def _windows(text: str, size: int, overlap: int) -> list[str]:
    words = text.split()
    step = max(1, size - overlap)
    return [" ".join(words[index : index + size]) for index in range(0, len(words), step) if words[index : index + size]]


class FixedChunker:
    name = "fixed"

    def __init__(self, size: int = 180, overlap: int = 30) -> None:
        self.size, self.overlap = size, overlap

    def split(self, text: str) -> list[TextChunk]:
        return [TextChunk(window, []) for window in _windows(text, self.size, self.overlap)]


class StructureAwareChunker:
    name = "structure_aware"

    def __init__(self, size: int = 240, overlap: int = 25) -> None:
        self.size, self.overlap = size, overlap

    def split(self, text: str) -> list[TextChunk]:
        headings: list[str] = []
        sections: list[tuple[list[str], list[str]]] = []
        current: list[str] = []
        for line in text.splitlines():
            heading = re.match(r"^(#{1,6})\s+(.+)$", line)
            if heading:
                if current:
                    sections.append((headings.copy(), current))
                    current = []
                level, label = len(heading.group(1)), heading.group(2).strip()
                headings = headings[: level - 1] + [label]
            else:
                current.append(line)
        if current:
            sections.append((headings.copy(), current))
        output: list[TextChunk] = []
        for path, lines in sections:
            content = "\n".join(lines).strip()
            if not content:
                continue
            prefix = (" > ".join(path) + "\n") if path else ""
            output.extend(TextChunk(prefix + window, path) for window in _windows(content, self.size, self.overlap))
        return output


class SentenceWindowChunker:
    name = "sentence_window"

    def __init__(self, sentences: int = 3, overlap: int = 1) -> None:
        self.sentences, self.overlap = sentences, overlap

    def split(self, text: str) -> list[TextChunk]:
        pieces = [item.strip() for item in re.split(r"(?<=[.!?])\s+", text.replace("\n", " ")) if item.strip()]
        step = max(1, self.sentences - self.overlap)
        return [TextChunk(" ".join(pieces[index : index + self.sentences]), []) for index in range(0, len(pieces), step) if pieces[index : index + self.sentences]]


def get_chunker(name: str) -> Chunker:
    options: dict[str, Chunker] = {item.name: item for item in (FixedChunker(), StructureAwareChunker(), SentenceWindowChunker())}
    try:
        return options[name]
    except KeyError as error:
        raise ValueError(f"unknown chunker {name!r}; choose from {', '.join(options)}") from error
