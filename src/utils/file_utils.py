import os
from typing import Dict


class FileUtils:
    """Minimal file utility helpers used by OutputManager."""

    @staticmethod
    def ensure_dir(path: str) -> str:
        os.makedirs(path, exist_ok=True)
        return path

    @staticmethod
    def write_text(path: str, content: str) -> str:
        FileUtils.ensure_dir(os.path.dirname(path) or ".")
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path


