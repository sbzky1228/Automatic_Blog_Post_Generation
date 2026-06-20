"""
generator.py - 記事生成モジュール
Claude APIを3ステップで呼び出して記事を生成する
"""

import json
import anthropic
from prompts import PromptBuilder


class ArticleGenerator:

    def __init__(self, config):
        self.config        = config
        self.client        = anthropic.Anthropic(api_key=config.api_key)
        self.prompt_builder = PromptBuilder()
        self._genres       = None  # キャッシュ用

    # -------------------------------------------------------
    # パブリックメソッド
    # -------------------------------------------------------

    def get_genres(self) -> list[dict]:
        """genres.jsonを読み込んで返す（2回目以降はキャッシュを返す）"""
        if self._genres is None:
            try:
                with open(self.config.genres_file, "r", encoding="utf-8") as f:
                    self._genres = json.load(f)
            except FileNotFoundError:
                raise FileNotFoundError(
                    f"❌ ジャンルファイルが見つかりません: {self.config.genres_file}"
                )
        return self._genres

    def generate(self, params: dict) -> str:
        """
        3ステップで記事を生成して返す

        Step1: 構成案（見出し）生成
        Step2: 各見出しの本文生成
        Step3: 導入文・まとめ生成
        Step4: 全体結合
        """

        # Step1: 構成案
        print("  📋 Step 1/3: 記事の構成を生成中...")
        outline = self._generate_outline(params)
        print("      ✅ 構成案が完成しました")

        # Step2: 本文
        print("  ✍️  Step 2/3: 本文を生成中...")
        body = self._generate_body(params, outline)
        print("      ✅ 本文が完成しました")

        # Step3: 導入文・まとめ
        print("  🎯 Step 3/3: 導入文とまとめを生成中...")
        intro_conclusion = self._generate_intro_conclusion(params, outline, body)
        print("      ✅ 導入文・まとめが完成しました")

        # Step4: 結合
        return self._combine_article(intro_conclusion, body)

    # -------------------------------------------------------
    # プライベートメソッド（各ステップ）
    # -------------------------------------------------------

    def _generate_outline(self, params: dict) -> str:
        prompt = self.prompt_builder.build_outline_prompt(params)
        return self._call_api(prompt, max_tokens=800)

    def _generate_body(self, params: dict, outline: str) -> str:
        prompt = self.prompt_builder.build_body_prompt(params, outline)
        return self._call_api(prompt, max_tokens=4000)

    def _generate_intro_conclusion(
        self, params: dict, outline: str, body: str
    ) -> str:
        prompt = self.prompt_builder.build_intro_conclusion_prompt(
            params, outline, body
        )
        return self._call_api(prompt, max_tokens=1500)

    def _combine_article(self, intro_conclusion: str, body: str) -> str:
        """導入文・まとめと本文を結合して完成記事を返す"""
        return f"{intro_conclusion}\n\n{body}"

    # -------------------------------------------------------
    # Claude API 共通呼び出し
    # -------------------------------------------------------

    def _call_api(self, prompt: str, max_tokens: int) -> str:
        """Claude APIを呼び出してテキストを返す（エラーハンドリング付き）"""
        try:
            response = self.client.messages.create(
                model=self.config.model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.content[0].text

        except anthropic.APIConnectionError:
            raise ConnectionError(
                "❌ ネットワーク接続エラー。インターネット接続を確認してください。"
            )
        except anthropic.AuthenticationError:
            raise ValueError(
                "❌ APIキーが無効です。.envファイルの ANTHROPIC_API_KEY を確認してください。"
            )
        except anthropic.RateLimitError:
            raise RuntimeError(
                "❌ APIの利用制限に達しました。しばらく待ってから再試行してください。"
            )
        except Exception as e:
            raise RuntimeError(f"❌ API呼び出しエラー: {e}")
