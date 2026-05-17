import os
import re
import sys
import tempfile
import shutil
import zipfile
from pathlib import Path
from bs4 import BeautifulSoup

def find_list(x, lists):
    """listsからxを含む項目lを取り出す"""
    for l in lists:
        if x in str(l):
            return l
    return None

def get_first_html(files):
    """最初に参照するhtml, xhtmlを探す"""
    html_path = find_list(".html", files)
    if html_path is None:
        htmls = find_list(".xhtml", files)
        html_path = htmls[0] if htmls is not None else None

    return html_path

def get_title_from_html(html):
    """htmlファイルから <meta name="DC.title" content="title"> を抽出"""
    content = html.read_text(encoding="utf-8")
    soup = BeautifulSoup(content, "html.parser")
    tag = soup.find("meta", attrs={"name": "DC.title"})
    title = tag.get("content") if tag else "None title"
    return sanitize_filename(title)

def sanitize_filename(filename):
    """ファイル名に使えない文字を置換する"""
    table = str.maketrans({
        '/': '／',
        '\\': '￥',
        ':': '：',
        '|': '｜',
        '*': '＊',
        '（': ' (',
        '）': ')',
        '(': ' (',
        '１': '1',
        '２': '2',
        '３': '3',
        '４': '4',
        '５': '5',
        '６': '6',
        '７': '7',
        '８': '8',
        '９': '9',
        '０': '0',
    })
    return filename.translate(table)

def rename_zip(input_file):
    # ファイル名変更
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        # 解凍
        with zipfile.ZipFile(input_file, 'r') as zip_ref:
            zip_ref.extractall(tmpdir)

        # ファイルリストを取得
        files = list(tmpdir.glob("**/*"))

        # HTMLからタイトル抽出
        first_html = get_first_html(files)
        output_title = get_title_from_html(first_html)

        # zip/cbz作成
        # output_path = f"{output_title}.cbz"
        # with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as out_zip:
            # for f in output_list:
                # out_zip.write(f, f.name)

        # print(f"✅ 出力完了: {output_path}")

    dir_name = os.path.dirname(os.path.abspath(input_file))
    new_path = os.path.join(dir_name, output_title + ".cbz")
    os.rename(input_file, new_path)

    print(f"✅ リネーム完了: {output_title}.cbz")

# 実行部
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python rename-zip.py <input.zip>")
        sys.exit(1)

    input_file = sys.argv[1]

    if not os.path.isfile(input_file):
        print(f"指定されたファイル {input_file} が見つかりません。")
        sys.exit(1)

    rename_zip(input_file)

