import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any


def _tokenize(text: str) -> list[str]:
    return [t.lower() for t in re.findall(r"\w+", text or "") if len(t) > 2]


def load_chunks(kb_dir: str | Path = "data/knowledge_base") -> list[dict[str, Any]]:
    base = Path(kb_dir)
    chunks: list[dict[str, Any]] = []
    if not base.exists():
        return chunks
    for md_file in sorted(base.glob("*.md")):
        text = md_file.read_text(encoding="utf-8")
        parts = md_file.stem.split("-")
        doc_id = f"{parts[0]}-{parts[1]}" if len(parts) >= 2 else md_file.stem
        sections = re.split(r"\n(?=#{1,3}\s+)", text.strip())
        for idx, sec in enumerate(sections):
            lines = [ln.strip() for ln in sec.splitlines() if ln.strip()]
            heading = lines[0].lstrip("#").strip() if lines else "Body"
            chunks.append({
                "document_id": doc_id,
                "title": md_file.stem,
                "section": heading,
                "chunk_id": f"{doc_id}-c{idx}",
                "text": sec.strip(),
            })
    return chunks


def retrieve(
    query: str,
    chunks: list[dict[str, Any]] | None = None,
    top_k: int = 3,
    min_score: float = 0.15,
) -> list[dict[str, Any]]:
    if chunks is None:
        chunks = load_chunks()
    if not chunks:
        return []

    q_tokens = _tokenize(query)
    if not q_tokens:
        return chunks[:top_k]

    doc_tokens = [_tokenize(f"{c.get('section', '')} {c.get('text', '')}") for c in chunks]
    n_docs = len(chunks)
    df: Counter[str] = Counter()
    for toks in doc_tokens:
        for term in set(toks):
            df[term] += 1

    q_tf = Counter(q_tokens)
    q_weights = {
        term: (1.0 + math.log(cnt)) * math.log((1.0 + n_docs) / (1.0 + df.get(term, 0))) + 1.0
        for term, cnt in q_tf.items()
    }
    q_norm = math.sqrt(sum(w * w for w in q_weights.values())) or 1.0

    scored: list[tuple[float, dict[str, Any]]] = []
    for chunk, toks in zip(chunks, doc_tokens):
        if not toks:
            continue
        tf = Counter(toks)
        d_weights = {
            term: (1.0 + math.log(cnt)) * math.log((1.0 + n_docs) / (1.0 + df.get(term, 0))) + 1.0
            for term, cnt in tf.items()
        }
        dot = sum(q_weights.get(t, 0.0) * w for t, w in d_weights.items())
        if dot <= 0.0:
            continue
        d_norm = math.sqrt(sum(w * w for w in d_weights.values())) or 1.0
        score = dot / (q_norm * d_norm)
        if score >= min_score:
            scored.append((score, chunk))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [chunk for _, chunk in scored[:top_k]]


def load_office_directory(path: str | Path = "data/office_directory.json") -> dict[str, Any]:
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
