import asyncio
import os
from db.core import JSONDatabase
from bot.assistant_manager import AssistantManager
from playback.queue_manager import QueueManager

async def test_system():
    # 1. Test isolated clone databases
    db1 = JSONDatabase.get_clone_db(1)
    db2 = JSONDatabase.get_clone_db(2)

    await db1.set("test", "val1")
    await db2.set("test", "val2")

    assert await db1.get("test") == "val1"
    assert await db2.get("test") == "val2"
    print("Isolated clone databases: PASS")

    # 2. Test Assistant load balancing
    am = AssistantManager()
    # Mock assistant adding
    class MockClient:
        def __init__(self, name): self.name = name

    c1 = MockClient("c1")
    c2 = MockClient("c2")
    am.assistants = [c1, c2]
    am.loads = {0: 0, 1: 0}

    assert am.get_least_loaded() == c1
    am.increment_load(c1)
    assert am.get_least_loaded() == c2
    am.increment_load(c2)
    am.increment_load(c2)
    assert am.get_least_loaded() == c1
    print("Assistant load balancing: PASS")

    # 3. Test Queue management
    qm = QueueManager()
    track1 = {"title": "T1"}
    track2 = {"title": "T2"}

    qm.add(100, track1)
    qm.add(100, track2)

    assert qm.get_current(100) == track1
    assert qm.get_next(100) == track2
    assert qm.get_next(100) == None
    print("Queue management: PASS")

if __name__ == "__main__":
    asyncio.run(test_system())
