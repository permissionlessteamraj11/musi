from typing import List, Dict, Any, Optional

class QueueManager:
    def __init__(self):
        self._queues: Dict[int, List[Dict[str, Any]]] = {} # chat_id -> list of tracks
        self._loop_state: Dict[int, int] = {} # 0: no loop, 1: loop track, 2: loop queue

    def add(self, chat_id: int, track: Dict[str, Any]):
        if chat_id not in self._queues:
            self._queues[chat_id] = []
        self._queues[chat_id].append(track)

    def get_next(self, chat_id: int) -> Optional[Dict[str, Any]]:
        if chat_id not in self._queues or not self._queues[chat_id]:
            return None

        loop = self._loop_state.get(chat_id, 0)
        if loop == 1: # loop track
            return self._queues[chat_id][0]
        elif loop == 2: # loop queue
            track = self._queues[chat_id].pop(0)
            self._queues[chat_id].append(track)
            return self._queues[chat_id][0]
        else:
            self._queues[chat_id].pop(0)
            if self._queues[chat_id]:
                return self._queues[chat_id][0]
            return None

    def get_current(self, chat_id: int) -> Optional[Dict[str, Any]]:
        if chat_id in self._queues and self._queues[chat_id]:
            return self._queues[chat_id][0]
        return None

    def clear(self, chat_id: int):
        self._queues[chat_id] = []

    def set_loop(self, chat_id: int, state: int):
        self._loop_state[chat_id] = state

    def get_queue(self, chat_id: int) -> List[Dict[str, Any]]:
        return self._queues.get(chat_id, [])

    def shuffle(self, chat_id: int):
        import random
        if chat_id in self._queues and len(self._queues[chat_id]) > 1:
            current = self._queues[chat_id][0]
            others = self._queues[chat_id][1:]
            random.shuffle(others)
            self._queues[chat_id] = [current] + others

    def remove(self, chat_id: int, index: int):
        if chat_id in self._queues and 0 < index < len(self._queues[chat_id]):
            self._queues[chat_id].pop(index)

queue_manager = QueueManager()
