import os
import random
from typing import List

class CookieManager:
    def __init__(self, cookies_dir: str = "cookies"):
        self.cookies_dir = cookies_dir
        self.cookie_files: List[str] = []
        self.reload_cookies()

    def reload_cookies(self):
        if os.path.exists(self.cookies_dir):
            self.cookie_files = [
                os.path.join(self.cookies_dir, f)
                for f in os.listdir(self.cookies_dir)
                if f.endswith(".txt")
            ]

    def get_random_cookie(self) -> str:
        if not self.cookie_files:
            return ""
        return random.choice(self.cookie_files)

cookie_manager = CookieManager()
