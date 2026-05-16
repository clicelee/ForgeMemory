from typing import List
import os

class TextChunker:
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        self.chunk_size = chunk_size or int(os.getenv("CHUNK_SIZE", 512))
        self.chunk_overlap = chunk_overlap or int(os.getenv("CHUNK_OVERLAP", 64))

    def chunk_text(self, text: str) -> List[str]:
        if not text:
            return []
            
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunks.append(text[start:end])
            start += self.chunk_size - self.chunk_overlap
            
        return chunks

text_chunker = TextChunker()
