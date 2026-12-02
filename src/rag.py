"""Retrieval over the knowledge base (RAG).

Default: TF-IDF on character n-grams – works offline, handles German compound words
and English questions. Each chunk keeps its source file so answers can cite it.
"""
import pathlib
import re

import numpy as np
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

KB_DIR = pathlib.Path(__file__).resolve().parents[1] / "knowledge"


@dataclass
class Chunk:
    source: str
    title: str
    text: str
    score: float = 0.0


class KnowledgeBase:
    def __init__(self, kb_dir=KB_DIR):
        self.chunks = []
        for f in sorted(pathlib.Path(kb_dir).glob("*.md")):
            lines = f.read_text(encoding="utf-8").splitlines()
            title = lines[0].lstrip("# ").strip()
            for sent in re.split(r"(?<=[.!?])\s+", " ".join(l for l in lines[1:] if l.strip())):
                if len(sent) > 20:
                    self.chunks.append(Chunk(f.name, title, sent.strip()))
        self.vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), lowercase=True, sublinear_tf=True)
        self.matrix = self.vec.fit_transform([f"{c.title} {c.text}" for c in self.chunks])

    def search(self, query, k=3, min_score=0.05, sources=None):
        """sources: optional metadata filter – only search these files."""
        sims = cosine_similarity(self.vec.transform([query]), self.matrix)[0]
        if sources:
            sims = [v if self.chunks[i].source in sources else 0.0 for i, v in enumerate(sims)]

            sims = np.array(sims)
        top = sims.argsort()[::-1][:k]
        return [Chunk(self.chunks[i].source, self.chunks[i].title, self.chunks[i].text, round(float(sims[i]), 3))
                for i in top if sims[i] >= min_score]
