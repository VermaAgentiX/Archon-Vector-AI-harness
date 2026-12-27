"""Encrypted credential vault for LLM API keys and integration secrets."""

from __future__ import annotations

import os
from cryptography.fernet import Fernet
from sqlalchemy import select
from backend.app.config import VAULT_KEY_PATH
from backend.app.database.models import CredentialRecord
from backend.app.database.session import AsyncSessionLocal


class CredentialVault:
    """Stores encrypted API keys in SQLite and resolves environment fallbacks safely."""

    ENV_FALLBACKS: dict[str, tuple[str, str]] = {
        "GEMINI_API_KEY": ("gemini", "GEMINI_API_KEY"),
        "GOOGLE_API_KEY": ("gemini", "GOOGLE_API_KEY"),
        "OPENAI_API_KEY": ("openai", "OPENAI_API_KEY"),
        "ANTHROPIC_API_KEY": ("anthropic", "ANTHROPIC_API_KEY"),
        "OPENAI_COMPAT_API_KEY": ("openai_compatible", "OPENAI_COMPAT_API_KEY"),
        "OPENAI_COMPAT_BASE_URL": ("openai_compatible", "OPENAI_COMPAT_BASE_URL"),
    }

    def __init__(self) -> None:
        self._fernet = Fernet(self._load_or_create_key())
        self._cache: dict[str, str] = {}

    @staticmethod
    def _load_or_create_key() -> bytes:
        if VAULT_KEY_PATH.exists():
            return VAULT_KEY_PATH.read_bytes().strip()
        key = Fernet.generate_key()
        VAULT_KEY_PATH.write_bytes(key)
        return key

    def encrypt(self, value: str) -> str:
        return self._fernet.encrypt(value.encode("utf-8")).decode("utf-8")

    def decrypt(self, token: str) -> str:
        return self._fernet.decrypt(token.encode("utf-8")).decode("utf-8")

    async def load_cache(self) -> None:
        async with AsyncSessionLocal() as session:
            rows = (await session.execute(select(CredentialRecord))).scalars().all()
            self._cache.clear()
            for row in rows:
                try:
                    self._cache[row.key_name] = self.decrypt(row.encrypted_value)
                except Exception:
                    continue

    async def upsert(self, provider: str, key_name: str, value: str) -> None:
        clean_key = key_name.strip().upper()
        encrypted = self.encrypt(value.strip())
        async with AsyncSessionLocal() as session:
            existing = (
                await session.execute(select(CredentialRecord).where(CredentialRecord.key_name == clean_key))
            ).scalar_one_or_none()
            if existing:
                existing.provider = provider
                existing.encrypted_value = encrypted
            else:
                session.add(
                    CredentialRecord(
                        id=clean_key.lower(),
                        provider=provider,
                        key_name=clean_key,
                        encrypted_value=encrypted,
                    )
                )
            await session.commit()
        self._cache[clean_key] = value.strip()

    async def delete(self, key_name: str) -> bool:
        clean_key = key_name.strip().upper()
        async with AsyncSessionLocal() as session:
            existing = (
                await session.execute(select(CredentialRecord).where(CredentialRecord.key_name == clean_key))
            ).scalar_one_or_none()
            if not existing:
                return False
            await session.delete(existing)
            await session.commit()
        self._cache.pop(clean_key, None)
        return True

    def get_secret(self, key_name: str) -> str | None:
        clean_key = key_name.strip().upper()
        if clean_key in self._cache and self._cache[clean_key]:
            return self._cache[clean_key]
        env_val = os.getenv(clean_key)
        if env_val:
            return env_val
        if clean_key == "GEMINI_API_KEY":
            return self._cache.get("GOOGLE_API_KEY") or os.getenv("GOOGLE_API_KEY")
        return None

    @staticmethod
    def mask(value: str | None) -> str:
        if not value:
            return ""
        if len(value) <= 8:
            return "*" * len(value)
        return f"{value[:4]}...{value[-4:]}"

    async def list_masked(self) -> list[dict[str, str | bool]]:
        async with AsyncSessionLocal() as session:
            rows = (await session.execute(select(CredentialRecord))).scalars().all()
            stored = {r.key_name: r for r in rows}

        entries: list[dict[str, str | bool]] = []
        seen: set[str] = set()
        for key_name, (provider, _) in self.ENV_FALLBACKS.items():
            seen.add(key_name)
            val = self.get_secret(key_name)
            source = "vault" if key_name in stored else ("env" if os.getenv(key_name) else "unset")
            entries.append(
                {
                    "key_name": key_name,
                    "provider": provider,
                    "is_set": bool(val),
                    "masked": self.mask(val),
                    "source": source,
                }
            )
        for key_name, rec in stored.items():
            if key_name in seen:
                continue
            val = self.get_secret(key_name)
            entries.append(
                {
                    "key_name": key_name,
                    "provider": rec.provider,
                    "is_set": bool(val),
                    "masked": self.mask(val),
                    "source": "vault",
                }
            )
        return entries


vault = CredentialVault()
