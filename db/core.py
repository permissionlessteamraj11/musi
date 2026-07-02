import os
import json
import asyncio
import shutil
import copy
import time
from filelock import FileLock
from typing import Any, Dict, List, Optional, Union

class JSONDatabase:
    _instances: Dict[str, 'JSONDatabase'] = {}

    def __new__(cls, filepath: str):
        filepath = os.path.abspath(filepath)
        if filepath not in cls._instances:
            instance = super(JSONDatabase, cls).__new__(cls)
            instance._init_db(filepath)
            cls._instances[filepath] = instance
        return cls._instances[filepath]

    def _init_db(self, filepath: str):
        self.filepath = filepath
        self.lock_path = f"{self.filepath}.lock"
        self.file_lock = FileLock(self.lock_path)
        self.async_lock = asyncio.Lock()
        self._cache: Dict[str, Any] = {}
        self._last_load_time = 0
        self._load_cache()

    def _load_cache(self, force: bool = False):
        if not os.path.exists(self.filepath):
            self._cache = {}
            return

        mtime = os.path.getmtime(self.filepath)
        if force or mtime > self._last_load_time:
            try:
                with open(self.filepath, 'r') as f:
                    self._cache = json.load(f)
                self._last_load_time = mtime
            except (json.JSONDecodeError, IOError):
                pass

    async def _save_internal(self):
        temp_file = f"{self.filepath}.tmp"
        cache_copy = copy.deepcopy(self._cache)

        def sync_save(data):
            with self.file_lock:
                with open(temp_file, 'w') as f:
                    json.dump(data, f, indent=4)
                os.replace(temp_file, self.filepath)

        await asyncio.to_thread(sync_save, cache_copy)
        self._last_load_time = time.time() # Approximation

    async def get(self, key: str, default: Any = None) -> Any:
        async with self.async_lock:
            self._load_cache()
            return self._cache.get(key, default)

    async def set(self, key: str, value: Any):
        async with self.async_lock:
            self._cache[key] = value
            await self._save_internal()

    async def update(self, data: Dict[str, Any]):
        async with self.async_lock:
            self._cache.update(data)
            await self._save_internal()

    async def delete(self, key: str):
        async with self.async_lock:
            if key in self._cache:
                del self._cache[key]
                await self._save_internal()

    async def all(self) -> Dict[str, Any]:
        async with self.async_lock:
            self._load_cache()
            return self._cache.copy()

    async def clear(self):
        async with self.async_lock:
            self._cache = {}
            await self._save_internal()

    @classmethod
    def get_clone_db(cls, bot_id: Union[int, str]):
        os.makedirs("db/clones", exist_ok=True)
        return cls(f"db/clones/{bot_id}.json")
