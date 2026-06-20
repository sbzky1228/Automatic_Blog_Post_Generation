# 📝 noteブログ記事 自動生成ツール（CLI版）

ターミナルで質問に答えるだけで、Claude AIがnoteブログ記事を自動生成するツールです。

---

## フォルダ構成

```
Automatic_Blog_Post_Generation/
├── .env                 # APIキー設定（自分で作成）
├── .env.example         # .envのサンプル
├── Automatic_Blog_Post_Generation.spec  # PyInstaller 用 spec
├── basic_design.md
├── config.py            # 設定管理
├── detailed_design.md
├── dist/                # PyInstaller ビルド出力
├── generator.py         # 記事生成ロジック
├── genres.json          # ジャンル一覧（自由に編集OK）
├── main.py              # メイン実行ファイル
├── prompts.py           # プロンプト管理
├── README.md
├── requirements.md
├── requirements.txt     # 依存ライブラリ
└── build/               # PyInstaller ビルドの一時出力
```

---

## セットアップ

### 1. ライブラリのインストール

```powershell
python -m pip install -r requirements.txt
```

### 2. APIキーの設定

`.env.example` をコピーして `.env` を作成し、APIキーを設定します。

```powershell
copy .env.example .env
```

`.env` を開いて編集：

```text
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx
```

> APIキーは https://console.anthropic.com/ から取得できます。


### 3. 依存関係を最新版に更新したい場合（任意）

```powershell
python -m pip install -U -r requirements.txt
```

---

## 実行方法

```powershell
python main.py
```

PyInstaller で実行ファイルを作成した場合は、`dist` フォルダ内の `Automatic_Blog_Post_Generation.exe` を使って実行します。

```powershell
dist\Automatic_Blog_Post_Generation.exe
```

---

## output フォルダについて

- `python main.py` で実行した場合：このリポジトリのルートに `output` フォルダが作成されます
- PyInstaller で作成した実行ファイルから実行した場合：実行ファイルの隣に `output` フォルダが作成されます

---

## 使い方の流れ

1. ジャンルを番号で選択
2. テーマを入力（例：「Pythonで副業を始める方法」）
3. ターゲット読者を番号で選択
4. 文体・トーンを番号で選択
5. 目標文字数を番号で選択
6. SEOキーワードを入力（任意）
7. 確認後、AIが記事を自動生成（数十秒〜数分）
8. `output/` フォルダに `.txt` で保存される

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

```text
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
- APIの利用料金は Anthropic の料金体系に従います
- `.env` は絶対に Git にコミットしないでください
