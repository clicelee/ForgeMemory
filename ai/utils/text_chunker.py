import os
from typing import List, Optional


class TextChunker:
    def __init__(self, chunk_size: Optional[int] = None, chunk_overlap: Optional[int] = None):
        self.chunk_size = int(os.getenv("CHUNK_SIZE", 512)) if chunk_size is None else chunk_size
        self.chunk_overlap = int(os.getenv("CHUNK_OVERLAP", 64)) if chunk_overlap is None else chunk_overlap
        if not 0 <= self.chunk_overlap < self.chunk_size:
            raise ValueError("CHUNK_OVERLAP must be at least 0 and smaller than CHUNK_SIZE")

    def chunk_text(self, text: str) -> List[str]:
        chunks = []
        start = 0
        while start < len(text):
            end = self._chunk_end(text, start)
            chunks.append(text[start:end])
            if end == len(text):
                break
            start = end - self.chunk_overlap
        return chunks

    def _chunk_end(self, text: str, start: int) -> int:
        """End on whitespace where possible: cutting "SP-200" to "SP-20" names another machine."""
        limit = start + self.chunk_size
        if limit >= len(text):
            return len(text)
        # Stay past the overlap so that the next chunk always moves forward.
        for end in range(limit, start + self.chunk_overlap, -1):
            if text[end].isspace():
                return end
        return limit


text_chunker = TextChunker()
