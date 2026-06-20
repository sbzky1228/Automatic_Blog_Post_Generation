"""
config.py - 設定管理モジュール
.envファイルからAPIキーやモデル名を読み込む
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    def __init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError(
                "❌ ANTHROPIC_API_KEY が設定されていません。\n"
                "   .env ファイルに ANTHROPIC_API_KEY=your_key を記載してください。"
            )

        self.model = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
        self.genres_file = os.getenv("GENRES_FILE", "genres.json")
