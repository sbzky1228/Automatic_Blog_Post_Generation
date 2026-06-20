"""
main.py - エントリーポイント
ターミナルでユーザーに質問し、回答をもとに記事を生成・保存する
"""

import os
import sys
from datetime import datetime

# srcフォルダを import パスに追加
sys.path.insert(0, os.path.dirname(__file__))

from config import Config
from generator import ArticleGenerator


# -------------------------------------------------------
# 選択肢の定義（genres.jsonと同様に、ここを編集して変更できる）
# -------------------------------------------------------

TARGETS = [
    "初心者・入門者",
    "中級者",
    "上級者・専門家",
    "全般（誰でも）",
]

TONES = [
    "フレンドリー・親しみやすい",
    "丁寧・礼儀正しい",
    "プロフェッショナル・専門的",
    "カジュアル・砕けた",
]

WORD_COUNTS = [
    ("500〜800字",   650),
    ("1000〜1500字", 1200),
    ("2000〜2500字", 2000),
    ("3000字以上",   3000),
]


# -------------------------------------------------------
# メイン処理
# -------------------------------------------------------

def main():
    print()
    print("=" * 55)
    print("  📝  noteブログ記事 自動生成ツール  ")
    print("=" * 55)
    print()

    # 設定読み込み
    try:
        config = Config()
    except ValueError as e:
        print(e)
        sys.exit(1)

    # ジェネレーター初期化
    generator = ArticleGenerator(config)

    # ジャンルファイル確認
    try:
        generator.get_genres()
    except FileNotFoundError as e:
        print(e)
        sys.exit(1)

    # ユーザー入力収集
    print("いくつか質問します。番号で選択してください。\n")
    params = collect_user_input(generator)

    # 入力内容の確認
    print()
    print("─" * 55)
    print("📄 入力内容の確認")
    print("─" * 55)
    print(f"  ジャンル  : {params['genre']['label']}")
    print(f"  テーマ    : {params['theme']}")
    print(f"  対象読者  : {params['target']}")
    print(f"  文体      : {params['tone']}")
    print(f"  文字数    : {params['word_count_label']}")
    if params["keywords"]:
        print(f"  キーワード: {', '.join(params['keywords'])}")
    print("─" * 55)
    print()

    confirm = input("この内容で記事を生成しますか？ [Y/n]: ").strip().lower()
    if confirm == "n":
        print("キャンセルしました。")
        sys.exit(0)

    # 記事生成
    print()
    print("⏳ 記事を生成中です。しばらくお待ちください...\n")

    try:
        article = generator.generate(params)
    except (ConnectionError, ValueError, RuntimeError) as e:
        print(f"\n{e}")
        sys.exit(1)

    # ファイル保存
    saved_path = save_article(article, params)

    # 完了メッセージ
    print()
    print("=" * 55)
    print("✅ 記事の生成が完了しました！")
    print(f"📁 保存先: {saved_path}")
    print("=" * 55)

    # プレビュー表示
    preview_article(article)
    # PyInstallerなどで生成した実行ファイルから起動した場合、
    # 終了直前に待機してウィンドウがすぐ閉じないようにする
    if getattr(sys, "frozen", False):
        input("終了するには Enter キーを押してください...\n")

# -------------------------------------------------------
# ユーザー入力収集
# -------------------------------------------------------

def collect_user_input(generator: ArticleGenerator) -> dict:
    """対話形式でユーザー入力を収集してparamsを返す"""

    # 1. ジャンル選択
    genres = generator.get_genres()
    genre_labels = [g["label"] for g in genres]
    idx = select_from_list("📚 ジャンルを選択してください", genre_labels)
    selected_genre = genres[idx]

    # 2. テーマ入力
    print()
    theme = ""
    while not theme:
        theme = input("📌 記事のテーマを入力してください: ").strip()
        if not theme:
            print("   ⚠️  テーマは必須です。入力してください。")

    # 3. ターゲット読者選択
    idx = select_from_list("👥 ターゲット読者を選択してください", TARGETS)
    target = TARGETS[idx]

    # 4. 文体・トーン選択
    idx = select_from_list("✍️  文体・トーンを選択してください", TONES)
    tone = TONES[idx]

    # 5. 文字数選択
    word_count_labels = [label for label, _ in WORD_COUNTS]
    idx = select_from_list("📏 希望文字数を選択してください", word_count_labels)
    word_count_label, word_count = WORD_COUNTS[idx]

    # 6. キーワード入力（任意）
    print()
    keywords_input = input(
        "🔑 SEOキーワードがあれば入力してください\n"
        "   （複数はカンマ区切り。不要はそのままEnter）: "
    ).strip()
    keywords = (
        [k.strip() for k in keywords_input.split(",") if k.strip()]
        if keywords_input
        else []
    )

    return {
        "genre":            selected_genre,
        "theme":            theme,
        "target":           target,
        "tone":             tone,
        "word_count":       word_count,
        "word_count_label": word_count_label,
        "keywords":         keywords,
    }


def select_from_list(prompt: str, options: list[str]) -> int:
    """
    番号選択の共通処理
    バリデーション付きでループし、選択された index（0始まり）を返す
    """
    print()
    print(f"{prompt}：")
    for i, option in enumerate(options, 1):
        print(f"  {i}. {option}")

    while True:
        try:
            raw = input(f"\n番号を入力してください（1〜{len(options)}）: ").strip()
            choice = int(raw)
            if 1 <= choice <= len(options):
                return choice - 1  # 0始まりのインデックスに変換
            print(f"   ⚠️  1〜{len(options)} の番号を入力してください。")
        except ValueError:
            print("   ⚠️  数字を入力してください。")


# -------------------------------------------------------
# ファイル保存・プレビュー
# -------------------------------------------------------

def save_article(article: str, params: dict) -> str:
    """
    生成した記事をテキストファイルに保存してパスを返す
    保存先: output/ フォルダ（なければ自動作成）
    """
    # output フォルダ作成
    base_dir = (
        os.path.dirname(sys.executable)
        if getattr(sys, "frozen", False)
        else os.path.dirname(__file__)
    )
    output_dir = os.path.join(base_dir, "output")
    os.makedirs(output_dir, exist_ok=True)

    # ファイル名生成
    timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
    theme_slug = (
        params["theme"][:15]
        .replace(" ", "_")
        .replace("/", "_")
        .replace("\\", "_")
    )
    filename = f"article_{timestamp}_{theme_slug}.txt"
    filepath = os.path.join(output_dir, filename)

    # メタ情報ヘッダーを追加して保存
    now_str = datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")
    keywords_str = (
        "、".join(params["keywords"]) if params["keywords"] else "なし"
    )

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"# {params['theme']}\n\n")
        f.write("=" * 50 + "\n")
        f.write(f"ジャンル      : {params['genre']['label']}\n")
        f.write(f"ターゲット    : {params['target']}\n")
        f.write(f"文体          : {params['tone']}\n")
        f.write(f"目標文字数    : {params['word_count_label']}\n")
        f.write(f"SEOキーワード : {keywords_str}\n")
        f.write(f"生成日時      : {now_str}\n")
        f.write("=" * 50 + "\n\n")
        f.write(article)

    return os.path.abspath(filepath)


def preview_article(article: str, chars: int = 200):
    """記事の冒頭をターミナルにプレビュー表示する"""
    print()
    print("─" * 55)
    print("📖 記事プレビュー（冒頭部分）")
    print("─" * 55)
    preview = article[:chars]
    print(preview)
    if len(article) > chars:
        print(f"\n... （全{len(article)}字）")
    print("─" * 55)


# -------------------------------------------------------
# エントリーポイント
# -------------------------------------------------------

if __name__ == "__main__":
    main()
