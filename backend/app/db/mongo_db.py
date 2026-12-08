"""MongoDB document store (via Motor) with automatic JSON/in-memory fallback."""

import asyncio
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from motor.motor_asyncio import AsyncIOMotorClient

from app.config import get_settings

logger = logging.getLogger("codepulse.mongo")


class DocumentStore:
    """Async repository for problems, test cases, and full submission logs.

    Attempts to connect to MongoDB via Motor on startup. If local MongoDB is
    unavailable, automatically falls back to an in-memory store persisted to a
    JSON file so all features remain fully functional with zero setup friction.
    """

    def __init__(self) -> None:
        settings = get_settings()
        self._mongo_uri = settings.mongo_uri
        self._db_name = settings.mongo_db_name
        self._fallback_path = Path(settings.mongo_fallback_path).resolve()

        self.mode: str = "uninitialized"
        self._client: Optional[AsyncIOMotorClient] = None
        self._db = None

        self._lock = asyncio.Lock()
        self._memory_problems: Dict[str, Dict[str, Any]] = {}
        self._memory_logs: List[Dict[str, Any]] = []

    async def connect(self) -> None:
        """Connect to MongoDB or activate the automatic JSON/in-memory fallback."""
        try:
            client = AsyncIOMotorClient(
                self._mongo_uri,
                serverSelectionTimeoutMS=1500,
                connectTimeoutMS=1500,
            )
            await client.admin.command("ping")
            self._client = client
            self._db = client[self._db_name]
            await self._db["problems"].create_index("slug", unique=True)
            await self._db["submission_logs"].create_index("submission_uid", unique=True)
            await self._db["submission_logs"].create_index([("created_at", -1)])
            self.mode = "mongodb"
            logger.info("Connected to MongoDB at %s (db=%s)", self._mongo_uri, self._db_name)
        except Exception as exc:
            logger.warning(
                "MongoDB unavailable (%s). Activating JSON/in-memory fallback at %s",
                exc,
                self._fallback_path,
            )
            self.mode = "json_fallback"
            self._load_fallback_file()

    async def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None

    def _load_fallback_file(self) -> None:
        self._fallback_path.parent.mkdir(parents=True, exist_ok=True)
        if self._fallback_path.exists():
            try:
                data = json.loads(self._fallback_path.read_text(encoding="utf-8"))
                self._memory_problems = {
                    p["slug"]: p for p in data.get("problems", []) if "slug" in p
                }
                self._memory_logs = data.get("submission_logs", [])
                return
            except Exception as exc:
                logger.warning("Failed reading fallback JSON (%s); starting fresh.", exc)
        self._memory_problems = {}
        self._memory_logs = []
        self._persist_fallback_sync()

    def _persist_fallback_sync(self) -> None:
        self._fallback_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "problems": list(self._memory_problems.values()),
            "submission_logs": self._memory_logs,
        }
        tmp_path = self._fallback_path.with_suffix(".tmp")
        tmp_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        tmp_path.replace(self._fallback_path)

    async def upsert_problems(self, problems: List[Dict[str, Any]]) -> None:
        if self.mode == "mongodb" and self._db is not None:
            col = self._db["problems"]
            for prob in problems:
                await col.update_one(
                    {"slug": prob["slug"]},
                    {"$set": prob},
                    upsert=True,
                )
            return

        async with self._lock:
            for prob in problems:
                self._memory_problems[prob["slug"]] = prob
            self._persist_fallback_sync()

    async def list_problems(self) -> List[Dict[str, Any]]:
        if self.mode == "mongodb" and self._db is not None:
            cursor = self._db["problems"].find({}, {"_id": 0}).sort("order", 1)
            return await cursor.to_list(length=100)

        async with self._lock:
            probs = list(self._memory_problems.values())
        probs.sort(key=lambda p: p.get("order", 999))
        return probs

    async def get_problem(self, slug: str) -> Optional[Dict[str, Any]]:
        if self.mode == "mongodb" and self._db is not None:
            return await self._db["problems"].find_one({"slug": slug}, {"_id": 0})

        async with self._lock:
            prob = self._memory_problems.get(slug)
            return json.loads(json.dumps(prob)) if prob else None

    async def insert_submission_log(self, log_doc: Dict[str, Any]) -> None:
        if self.mode == "mongodb" and self._db is not None:
            await self._db["submission_logs"].insert_one(dict(log_doc))
            return

        async with self._lock:
            self._memory_logs.insert(0, log_doc)
            # Cap fallback log history at 1000 entries to keep JSON fast
            if len(self._memory_logs) > 1000:
                self._memory_logs = self._memory_logs[:1000]
            self._persist_fallback_sync()

    async def get_submission_logs(
        self,
        *,
        username: Optional[str] = None,
        problem_slug: Optional[str] = None,
        limit: int = 25,
    ) -> List[Dict[str, Any]]:
        if self.mode == "mongodb" and self._db is not None:
            query: Dict[str, Any] = {}
            if username:
                query["username"] = username
            if problem_slug:
                query["problem_slug"] = problem_slug
            cursor = (
                self._db["submission_logs"]
                .find(query, {"_id": 0})
                .sort("created_at", -1)
                .limit(limit)
            )
            return await cursor.to_list(length=limit)

        async with self._lock:
            results = []
            for doc in self._memory_logs:
                if username and doc.get("username") != username:
                    continue
                if problem_slug and doc.get("problem_slug") != problem_slug:
                    continue
                results.append(doc)
                if len(results) >= limit:
                    break
            return results

    async def get_submission_log_by_uid(self, submission_uid: str) -> Optional[Dict[str, Any]]:
        if self.mode == "mongodb" and self._db is not None:
            return await self._db["submission_logs"].find_one(
                {"submission_uid": submission_uid}, {"_id": 0}
            )

        async with self._lock:
            for doc in self._memory_logs:
                if doc.get("submission_uid") == submission_uid:
                    return doc
            return None


document_store = DocumentStore()
