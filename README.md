# 📝 noteブログ記事 自動生成ツール（CLI版）

ターミナルで質問に答えるだけで、Claude AIがnoteブログ記事を自動生成するツールです。

---

## フォルダ構成

```
blog_generator/
├── src/
│   ├── main.py        # メイン（ここを実行する）
│   ├── generator.py   # 記事生成ロジック
│   ├── prompts.py     # プロンプト管理
│   └── config.py      # 設定管理
├── docs/
│   ├── requirements.md   # 要求仕様書
│   ├── basic_design.md   # 基本設計書
│   └── detailed_design.md # 詳細設計書
├── output/            # 生成記事の保存先（自動作成）
├── genres.json        # ジャンル一覧（自由に編集OK）
├── requirements.txt   # 依存ライブラリ
├── .env               # APIキー設定（自分で作成）
├── .env.example       # .envのサンプル
└── README.md
```

---

## セットアップ

### 1. ライブラリのインストール

```bash
pip install -r requirements.txt
```

### 2. APIキーの設定

`.env.example` をコピーして `.env` を作成し、APIキーを設定します。

```bash
cp .env.example .env
```

`.env` を開いて編集：
```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx
```

> APIキーは https://console.anthropic.com/ から取得できます。

---

## 実行方法

```bash
cd src
python main.py
```

---

## 使い方の流れ

```
1. ジャンルを番号で選択
2. テーマを入力（例：「Pythonで副業を始める方法」）
3. ターゲット読者を番号で選択
4. 文体・トーンを番号で選択
5. 目標文字数を番号で選択
6. SEOキーワードを入力（任意）
7. 確認後、AIが記事を自動生成（30秒〜2分）
8. output/ フォルダに .txt で保存される
```

---

## ジャンルの追加・変更

`genres.json` を編集するだけでOK。コードの変更は不要です。

```json
[
  { "id": "your_id", "label": "あなたのジャンル名" }
]
```

---

## 生成されるファイル

```
output/article_20260619_103000_Pythonで副業を始める方.txt
```

ファイル先頭にメタ情報が記載されます：
```
# テーマ名

ジャンル      : テクノロジー・IT
ターゲット    : 初心者・入門者
文体          : フレンドリー・親しみやすい
目標文字数    : 2000〜2500字
SEOキーワード : Python、副業
生成日時      : 2026年06月19日 10:30:00
```

---

## 注意事項

- インターネット接続が必要です
- APIの利用料金はAnthropicの料金体系に従います
- `.env` は絶対にGitにコミットしないでください
