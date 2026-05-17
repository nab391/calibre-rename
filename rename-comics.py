import os
import sys
import re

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

def rename_comics(input_file, digits):
    # 想定input_file: title num (publisher).cbz
    # titleは書籍名。フォーマットは不定。そのまま使う
    # numは巻数。数字単体、(nn)のようなカッコ付きの2種が確認済み。
    # 第nn巻の表記に変更する。桁数はdigitsでゼロ埋め
    # publisherは出版社名。括弧含めて不要

    # 拡張子とベース名に分ける
    dirname = os.path.dirname(input_file)
    basename = os.path.basename(input_file)
    orig_name, ext = os.path.splitext(basename)
    name = sanitize_filename(orig_name)

    # 正規表現で解析
    # 例: "NARUTO 5 (集英社).cbz" → title="NARUTO", num="5", pub="集英社"
    #match = re.match(r'^(.*?)[\s_]*\(?(\d+)\)?[\s_]*\((.*?)\)$', name)
    match = re.match(r'^(.*?)[\s_]+\(?(\d+)\)?[\s_]*(\(.*\))?$', name)
    if not match:
        # print(f"ファイル名の形式が想定と異なります: {basename}")
        return

    title, num, publisher = match.groups()
    num_padded = str(num).zfill(int(digits))
    new_name = f"{title} 第{num_padded}巻{ext}"
    new_path = os.path.join(dirname, new_name)
    #print(new_name)
    #exit()

    # 実行
    os.rename(input_file, new_path)
    print(f"リネーム完了: {basename} → {new_name}.{ext}")

# 実行部
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python rename-comics.py <input.cbz|zip> [digits]")
        sys.exit(1)

    input_file = sys.argv[1]
    digits = sys.argv[2] if len(sys.argv) > 2 else "2"

    if not os.path.isfile(input_file):
        print(f"指定されたファイル {input_file} が見つかりません。")
        sys.exit(1)

    rename_comics(input_file, digits)

