# RAG 서비스 - 버크셔 주주서한 원문 검색 인덱스 및 검색
# 원본 2.8MB 주주서한을 청크로 나누어 벡터 인덱싱하고, 질문과 관련된 부분을 검색

import os
import pickle
from pathlib import Path

# 원본 파일 경로 (stock_vibe_app 기준 상위 폴더)
LETTERS_PATH = Path(__file__).parent.parent.parent / "Berkshire-Hathaway-Letters-to-Shareholders-to2024.md"
INDEX_DIR = Path(__file__).parent.parent / "data" / "rag_index"
INDEX_DIR.mkdir(parents=True, exist_ok=True)

CHUNK_SIZE = 1200  # 청크 크기 (문자 수)
CHUNK_OVERLAP = 200  # 청크 간 겹침
TOP_K = 4  # 검색 결과 상위 k개

_embedding_model = None
_faiss_index = None
_chunks = None


def _load_embedding_model():
    """Sentence Transformer 임베딩 모델 로드 (지연 로딩, 캐싱)"""
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer
        # 다국어 지원 경량 모델 (한국어+영어)
        _embedding_model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    return _embedding_model


def _split_text(text: str) -> list:
    """원문을 청크로 분할 (오버랩 포함)"""
    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end]
        # 문단 단위로 깔끔하게 자르기
        if end < len(text):
            last_newline = chunk.rfind("\n\n")
            if last_newline > CHUNK_SIZE // 2:
                chunk = chunk[:last_newline]
                end = start + last_newline
        chunks.append(chunk.strip())
        start = end - CHUNK_OVERLAP
        if start >= len(text):
            break
    return [c for c in chunks if len(c) > 100]  # 너무 짧은 청크 제외


def _build_index():
    """원본을 읽어 벡터 인덱스 생성 (최초 1회, 결과 캐싱)"""
    index_file = INDEX_DIR / "faiss.index"
    chunks_file = INDEX_DIR / "chunks.pkl"

    if index_file.exists() and chunks_file.exists():
        import faiss
        idx = faiss.read_index(str(index_file))
        with open(chunks_file, "rb") as f:
            chunks = pickle.load(f)
        return idx, chunks

    if not LETTERS_PATH.exists():
        return None, []

    text = LETTERS_PATH.read_text(encoding="utf-8", errors="ignore")
    chunks = _split_text(text)
    if not chunks:
        return None, []

    model = _load_embedding_model()
    embeddings = model.encode(chunks, show_progress_bar=False, convert_to_numpy=True)

    import faiss
    import numpy as np
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings.astype(np.float32))

    faiss.write_index(index, str(index_file))
    with open(chunks_file, "wb") as f:
        pickle.dump(chunks, f)

    return index, chunks


def _ensure_index():
    """인덱스가 없으면 생성, 있으면 로드"""
    global _faiss_index, _chunks
    if _faiss_index is None:
        _faiss_index, _chunks = _build_index()
    return _faiss_index, _chunks


def search_letters(query: str, top_k: int = TOP_K) -> list:
    """
   質問と関連する 주주서한 원문 청크 검색
    Returns: [{text, score, source}] 리스트
    """
    index, chunks = _ensure_index()
    if index is None or not chunks:
        return []

    model = _load_embedding_model()
    query_emb = model.encode([query], show_progress_bar=False, convert_to_numpy=True).astype("float32")

    import numpy as np
    distances, indices = index.search(query_emb, min(top_k, len(chunks)))

    results = []
    for dist, idx in zip(distances[0], indices[0]):
        if idx < len(chunks):
            results.append({
                "text": chunks[idx],
                "score": float(dist),
                "source": "버크셔 주주서한 원문"
            })
    return results


def get_rag_context(query: str) -> str:
    """질문에 대한 RAG 컨텍스트 문자열 생성 (AI 프롬프트에 삽입용)"""
    results = search_letters(query)
    if not results:
        return ""

    parts = ["다음은 버크셔 해서웨이 주주서한(1977-2024) 원문에서 질문과 관련된抜粋입니다:\n"]
    for i, r in enumerate(results, 1):
        snippet = r["text"][:600]
        parts.append(f"[원문抜粋 {i}]\n{snippet}\n")
    parts.append("\n위 원문抜粋과 버핏 6대원칙을 바탕으로 답변하세요.")
    return "\n".join(parts)
