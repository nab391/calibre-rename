import os
import re
import sys

def get_title_from_pdf(pdf):
    """pdfファイルからtitleを抽出"""
    from pypdf import PdfReader
    reader = PdfReader(pdf)
    meta = reader.metadata
    title = meta.title if meta and meta.title else None
    if not title:
        print("タイトルが取得できませんでした。")
        sys.exit(1)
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

def rename_pdf(input_file):
    # PDFからタイトル抽出
    output_title = get_title_from_pdf(input_file)

    # ファイル名変更
    dir_name = os.path.dirname(os.path.abspath(input_file))
    new_path = os.path.join(dir_name, output_title + ".pdf")
    os.rename(input_file, new_path)

    print(f"✅ リネーム完了: {output_title}.pdf")

# 実行部
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python rename_pdf.py <input.pdf>")
        sys.exit(1)

    input_file = sys.argv[1]

    if not os.path.isfile(input_file):
        print(f"指定されたファイル {input_file} が見つかりません。")
        sys.exit(1)

    rename_pdf(input_file)

