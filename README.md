# calibre-rename-tools

Calibre のライブラリから書籍ファイルを取り出し、メタデータに基づいてリネームするスクリプト群。

## 何をするか

Calibre のライブラリ構造（`著者名/タイトル/ファイル`）から epub / PDF / zip(cbz) をカレントディレクトリにコピーし、各ファイルの内部メタデータに含まれるタイトルをファイル名として付け直す。

| スクリプト | 対象 | タイトル取得元 |
|---|---|---|
| `rename-epub.py` | `.epub` | OPF の `dc:title` |
| `rename-pdf.py` | `.pdf` | PDF メタデータの `title` |
| `rename-zip.py` | `.zip` | ZIP 内 HTML の `<meta name="DC.title">` → `.cbz` にリネーム |
| `rename-comics.py` | `.cbz` | ファイル名のパターン解析（`タイトル 巻数 (出版社).cbz` → `タイトル 第NN巻.cbz`） |

`rename.sh` はこれらをまとめて呼び出すエントリポイント。

## セットアップ

```bash
pip install -r requirements.txt
```

## 使い方

Calibre ライブラリのルートにスクリプトを置いて実行する。

```bash
bash rename.sh
```

各スクリプトは単体でも使える。

```bash
python3 rename-epub.py book.epub
python3 rename-pdf.py book.pdf
python3 rename-zip.py book.zip
python3 rename-comics.py "NARUTO 5 (集英社).cbz" 2   # 桁数省略時は 2
```

## 注意

- `rename.sh` はファイルを**コピー**してからリネームする（epub / pdf / zip）。元のライブラリには手を加えない。
- cbz はコピーせず**直接リネーム**する（スクリプト内の `cp` がコメントアウトされている）。
- ファイル名に使えない記号は全角・半角で置換される（例: `/` → `／`、全角数字 → 半角）。
- 手元で動けばいい程度の品質。エッジケースは適宜直して使うこと。
