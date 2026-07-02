import asyncio
from pyrogram import Client
from typing import List, Dict

class AssistantManager:
    def __init__(self):
        self.assistants: List[Client] = []
        self.loads: Dict[int, int] = {} # assistant_index -> concurrent_vcs

    async def add_assistant(self, api_id: int, api_hash: str, session_string: str):
        client = Client(
            name=f"assistant_{len(self.assistants)}",
            api_id=api_id,
            api_hash=api_hash,
            session_string=session_string,
            no_updates=True
        )
        await client.start()
        idx = len(self.assistants)
        self.assistants.append(client)
        self.loads[idx] = 0
        return client

    def get_least_loaded(self) -> Client:
        if not self.assistants:
            raise Exception("No assistants available")

        sorted_loads = sorted(self.loads.items(), key=lambda x: x[1])
        idx = sorted_loads[0][0]
        return self.assistants[idx]

    def increment_load(self, client: Client):
        for idx, c in enumerate(self.assistants):
            if c == client:
                self.loads[idx] += 1
                break

    def decrement_load(self, client: Client):
        for idx, c in enumerate(self.assistants):
            if c == client:
                self.loads[idx] = max(0, self.loads[idx] - 1)
                break

assistant_manager = AssistantManager()
