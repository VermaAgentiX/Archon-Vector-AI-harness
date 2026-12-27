"""SQLite-backed Agent Memory & Local Vector Similarity Store."""

from __future__ import annotations

import hashlib
import json
import math
import re
import uuid
from typing import Any

from sqlalchemy import delete, select

from backend.app.database.models import MemoryEntryRecord
from backend.app.database.session import AsyncSessionLocal


def _compute_local_embedding(text: str, dims: int = 64) -> list[float]:
    """Deterministic feature-hashed embedding vector for fast local cosine search."""
    vec = [0.0] * dims
    tokens = re.findall(r"[a-zA-Z0-9_]+", text.lower())
    if not tokens:
        return vec
    for tok in tokens:
        digest = hashlib.sha256(tok.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:2], "little") % dims
        sign = 1.0 if (digest[2] & 1) == 0 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 5) for v in vec]


def _cosine(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    return sum(x * y for x, y in zip(a, b))


class MemoryStore:
    """Manages conversation, short-term, long-term, and vector memory in SQLite."""

    async def write(
        self,
        *,
        namespace: str = "default",
        memory_type: str = "short_term",
        key: str = "",
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        entry_id = str(uuid.uuid4())
        emb = _compute_local_embedding(content)
        rec = MemoryEntryRecord(
            id=entry_id,
            namespace=namespace or "default",
            memory_type=memory_type or "short_term",
            key=key,
            content=content,
            metadata_json=json.dumps(metadata or {}),
            embedding_json=json.dumps(emb),
        )
        async with AsyncSessionLocal() as session:
            session.add(rec)
            await session.commit()
        return {
            "id": entry_id,
            "namespace": rec.namespace,
            "memory_type": rec.memory_type,
            "key": rec.key,
            "content": rec.content,
            "metadata": metadata or {},
        }

    async def list_entries(
        self,
        *,
        namespace: str | None = None,
        memory_type: str | None = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        async with AsyncSessionLocal() as session:
            stmt = select(MemoryEntryRecord).order_by(MemoryEntryRecord.created_at.desc()).limit(limit)
            if namespace:
                stmt = stmt.where(MemoryEntryRecord.namespace == namespace)
            if memory_type:
                stmt = stmt.where(MemoryEntryRecord.memory_type == memory_type)
            rows = (await session.execute(stmt)).scalars().all()
        return [
            {
                "id": r.id,
                "namespace": r.namespace,
                "memory_type": r.memory_type,
                "key": r.key,
                "content": r.content,
                "metadata": json.loads(r.metadata_json or "{}"),
                "created_at": r.created_at.isoformat() if r.created_at else "",
            }
            for r in rows
        ]

    async def search(
        self,
        query: str,
        *,
        namespace: str | None = None,
        memory_type: str | None = None,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        async with AsyncSessionLocal() as session:
            stmt = select(MemoryEntryRecord)
            if namespace:
                stmt = stmt.where(MemoryEntryRecord.namespace == namespace)
            if memory_type:
                stmt = stmt.where(MemoryEntryRecord.memory_type == memory_type)
            rows = (await session.execute(stmt)).scalars().all()

        q_vec = _compute_local_embedding(query)
        q_tokens = set(re.findall(r"[a-zA-Z0-9_]+", query.lower()))
        scored: list[tuple[float, MemoryEntryRecord]] = []
        for r in rows:
            emb = json.loads(r.embedding_json or "[]")
            cos = _cosine(q_vec, emb)
            doc_tokens = set(re.findall(r"[a-zA-Z0-9_]+", r.content.lower()))
            overlap = len(q_tokens & doc_tokens) / max(1, len(q_tokens))
            score = round(0.6 * cos + 0.4 * overlap, 4)
            scored.append((score, r))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            {
                "id": r.id,
                "namespace": r.namespace,
                "memory_type": r.memory_type,
                "key": r.key,
                "content": r.content,
                "score": score,
                "metadata": json.loads(r.metadata_json or "{}"),
                "created_at": r.created_at.isoformat() if r.created_at else "",
            }
            for score, r in scored[:top_k]
        ]

    async def clear(self, namespace: str | None = None) -> int:
        async with AsyncSessionLocal() as session:
            stmt = delete(MemoryEntryRecord)
            if namespace:
                stmt = stmt.where(MemoryEntryRecord.namespace == namespace)
            res = await session.execute(stmt)
            await session.commit()
            return int(res.rowcount or 0)


memory_store = MemoryStore()
