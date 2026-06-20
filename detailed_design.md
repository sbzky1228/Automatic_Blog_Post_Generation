# 詳細設計書
## noteブログ記事自動生成ツール（CLI版）

---

## 1. config.py

### クラス：Config

| 属性 | 型 | 説明 | デフォルト値 |
|------|-----|------|------------|
| `api_key` | str | AnthropicのAPIキー | 環境変数 `ANTHROPIC_API_KEY` |
| `model` | str | 使用するClaudeモデル | `claude-sonnet-4-6` |
| `genres_file` | str | ジャンルJSONのパス | `genres.json` |

**初期化処理：**
- `python-dotenv` で `.env` を読み込む
- `ANTHROPIC_API_KEY` が未設定の場合は `ValueError` を raise する

---

## 2. prompts.py

### クラス：PromptBuilder

#### メソッド一覧

| メソッド名 | 引数 | 戻り値 | 説明 |
|-----------|------|--------|------|
| `build_outline_prompt` | params: dict | str | 構成案生成プロンプト |
| `build_body_prompt` | params: dict, outline: str | str | 本文生成プロンプト |
| `build_intro_conclusion_prompt` | params: dict, outline: str, body: str | str | 導入文・まとめ生成プロンプト |

#### プロンプト設計方針

- ロール指定：「noteブログ記事作成の専門家」
- 各プロンプトに記事情報（ジャンル/テーマ/ターゲット/文体/文字数）を埋め込む
- キーワードが指定されている場合のみキーワード指示を追加する
- 出力形式を明示してパース不要にする

---

## 3. generator.py

### クラス：ArticleGenerator

#### コンストラクタ引数
| 引数 | 型 | 説明 |
|------|-----|------|
| `config` | Config | 設定オブジェクト |

#### メソッド一覧

| メソッド名 | 引数 | 戻り値 | 説明 |
|-----------|------|--------|------|
| `get_genres` | なし | list[dict] | genres.jsonを読み込んで返す（キャッシュあり）|
| `generate` | params: dict | str | 3ステップで記事全体を生成して返す |
| `_generate_outline` | params: dict | str | Step1: 構成案生成 |
| `_generate_body` | params: dict, outline: str | str | Step2: 本文生成 |
| `_generate_intro_conclusion` | params: dict, outline: str, body: str | str | Step3: 導入・まとめ生成 |
| `_combine_article` | intro: str, body: str | str | Step4: 全体結合 |
| `_call_api` | prompt: str, max_tokens: int | str | Claude API共通呼び出し（エラーハンドリング含む） |

#### API呼び出し仕様

| Step | max_tokens | 用途 |
|------|-----------|------|
| Step1 構成案 | 800 | 見出し一覧（短め） |
| Step2 本文 | 4000 | 各見出しの本文（長め） |
| Step3 導入・まとめ | 1500 | 導入文とまとめ |

---

## 4. main.py

### 関数一覧

| 関数名 | 引数 | 戻り値 | 説明 |
|--------|------|--------|------|
| `main` | なし | None | エントリーポイント |
| `collect_user_input` | generator: ArticleGenerator | dict | 対話でユーザー入力を収集してparamsを返す |
| `select_from_list` | prompt: str, options: list | int | 番号選択の共通処理（バリデーション付き） |
| `save_article` | article: str, params: dict | str | ファイルに保存してパスを返す |
| `preview_article` | article: str | None | 冒頭200字をターミナルに表示 |

### 入力選択肢定義

```python
TARGETS = [
    "初心者・入門者",
    "中級者",
    "上級者・専門家",
    "全般（誰でも）"
]

TONES = [
    "フレンドリー・親しみやすい",
    "丁寧・礼儀正しい",
    "プロフェッショナル・専門的",
    "カジュアル・砕けた"
]

WORD_COUNTS = [
    ("500〜800字",   650),
    ("1000〜1500字", 1200),
    ("2000〜2500字", 2000),
    ("3000字以上",   3000),
]
```

### ファイル保存仕様

```python
# 保存先
output_dir = "output"

# ファイル名
# 例: article_20260619_103000_Pythonで副業を始める方.txt
timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
theme_slug = params["theme"][:15]  # 最大15文字
filename   = f"article_{timestamp}_{theme_slug}.txt"
```

---

## 5. エラーハンドリング詳細

```python
# APIキー未設定
if not self.api_key:
    raise ValueError("❌ ANTHROPIC_API_KEY が設定されていません")

# API呼び出し失敗
try:
    response = self.client.messages.create(...)
except anthropic.APIConnectionError:
    print("❌ ネットワーク接続エラー。インターネット接続を確認してください。")
except anthropic.AuthenticationError:
    print("❌ APIキーが無効です。.envファイルを確認してください。")
except anthropic.RateLimitError:
    print("❌ APIの利用制限に達しました。しばらく待ってから再試行してください。")
except Exception as e:
    print(f"❌ 予期せぬエラー: {e}")
```
