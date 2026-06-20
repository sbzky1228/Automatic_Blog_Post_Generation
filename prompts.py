"""
prompts.py - プロンプト構築モジュール
各生成ステップで使うプロンプトをまとめて管理する
ジャンルやテーマを変えてもここを修正するだけで対応できる
"""


class PromptBuilder:

    def build_outline_prompt(self, params: dict) -> str:
        """Step1: 記事の構成案（見出し一覧）を生成するプロンプト"""
        genre       = params["genre"]["label"]
        theme       = params["theme"]
        target      = params["target"]
        tone        = params["tone"]
        word_count  = params["word_count"]
        keywords    = params.get("keywords", [])

        keywords_text = (
            f"\n- SEOキーワード: {', '.join(keywords)}" if keywords else ""
        )

        return f"""あなたはnote（ブログプラットフォーム）の記事作成専門家です。
以下の条件で記事の構成案（見出し一覧）を作成してください。

## 記事条件
- ジャンル: {genre}
- テーマ: {theme}
- ターゲット読者: {target}
- 文体・トーン: {tone}
- 目標文字数: {word_count}字{keywords_text}

## 要件
- 見出しは3〜5個
- 各見出しに内容説明を1行で追加する
- noteらしく、読者が読みたくなる見出しにする
- 「はじめに」「まとめ」は含めない（別途生成するため）

## 出力形式（この形式を厳守してください）
## [見出し1]
→ [この見出しで書く内容の説明（1行）]

## [見出し2]
→ [この見出しで書く内容の説明（1行）]

（以下同様）
"""

    def build_body_prompt(self, params: dict, outline: str) -> str:
        """Step2: 各見出しの本文を生成するプロンプト"""
        genre       = params["genre"]["label"]
        theme       = params["theme"]
        target      = params["target"]
        tone        = params["tone"]
        word_count  = params["word_count"]
        keywords    = params.get("keywords", [])

        keywords_text = (
            f"\n- キーワードを自然に文章に盛り込む: {', '.join(keywords)}"
            if keywords else ""
        )

        section_words = word_count // 4  # 見出し1つあたりの目安文字数

        return f"""あなたはnote（ブログプラットフォーム）の記事作成専門家です。
以下の構成案をもとに、各見出しの本文を書いてください。

## 記事条件
- ジャンル: {genre}
- テーマ: {theme}
- ターゲット読者: {target}
- 文体・トーン: {tone}
- 目標文字数: {word_count}字（合計）{keywords_text}

## 構成案
{outline}

## 要件
- 各見出しの本文を{section_words}字前後で書く
- {target}に合った言葉選びをする
- {tone}な文体で統一する
- 具体例や体験談を交えて読みやすくする
- 「はじめに」「まとめ」は含めない（別途生成するため）
- 見出しタグ（##）はそのまま残して本文を追記する

## 出力形式
構成案の各見出し（## ）の直下に本文を書いてください。
"""

    def build_intro_conclusion_prompt(
        self, params: dict, outline: str, body: str
    ) -> str:
        """Step3: 導入文とまとめを生成するプロンプト"""
        genre   = params["genre"]["label"]
        theme   = params["theme"]
        target  = params["target"]
        tone    = params["tone"]

        # 本文が長い場合は冒頭だけ参考として渡す
        body_preview = body[:600] + "..." if len(body) > 600 else body

        return f"""あなたはnote（ブログプラットフォーム）の記事作成専門家です。
以下の記事本文に合わせた「はじめに（導入文）」と「まとめ」を書いてください。

## 記事条件
- ジャンル: {genre}
- テーマ: {theme}
- ターゲット読者: {target}
- 文体・トーン: {tone}

## 記事の構成
{outline}

## 記事本文（参考）
{body_preview}

## 要件
- はじめに（200〜300字）
  - 読者の悩みや共感から入る
  - この記事を読むと何が得られるかを伝える
  - 最後まで読みたくなる書き方にする
- まとめ（200〜300字）
  - 記事の要点を3点以内で整理する
  - 読者への行動を促す言葉で締める
  - {tone}な文体で書く

## 出力形式（この形式を厳守してください）
## はじめに
[導入文をここに書く]

## まとめ
[まとめ文をここに書く]
"""
