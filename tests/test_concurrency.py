import asyncio
import os
import sys
from db.core import JSONDatabase

async def simulate_writes(db, worker_id, num_writes):
    for i in range(num_writes):
        # We need atomic increment. The current get/set is not atomic.
        # But in our DB, we don't have atomic increment yet.
        # However, each worker writes to its OWN key, so it should be fine
        # UNLESS _load_cache() in get() overwrites the in-memory cache
        # while another coroutine just updated it but hasn't finished saving.
        current = await db.get(f"worker_{worker_id}", 0)
        await db.set(f"worker_{worker_id}", current + 1)
        await asyncio.sleep(0.01)

async def test_concurrency():
    db_file = "db/test_concurrency.json"
    if os.path.exists(db_file):
        os.remove(db_file)
    if os.path.exists(f"{db_file}.lock"):
        os.remove(f"{db_file}.lock")

    db = JSONDatabase(db_file)
    num_workers = 10
    writes_per_worker = 50

    workers = [simulate_writes(db, i, writes_per_worker) for i in range(num_workers)]
    await asyncio.gather(*workers)

    # Reload from disk to verify
    db_final = JSONDatabase(db_file)
    all_data = await db_final.all()

    for i in range(num_workers):
        val = all_data.get(f"worker_{i}")
        if val != writes_per_worker:
            print(f"FAILURE: Worker {i} expected {writes_per_worker}, got {val}")
            sys.exit(1)

    print(f"SUCCESS: Concurrency test passed with {num_workers} workers.")

if __name__ == "__main__":
    asyncio.run(test_concurrency())
