import os
import sys
import zipfile
import xml.etree.ElementTree as ET

def get_title_from_epub(epub):
    """epubファイルからtitleを抽出"""
    with zipfile.ZipFile(epub) as z:
        opf_files = [n for n in z.namelist() if n.endswith('.opf')]
        if not opf_files:
            print("OPFファイルが見つかりませんでした。")
            sys.exit(1)
        content = z.read(opf_files[0])

    root = ET.fromstring(content)
    ns = {'dc': 'http://purl.org/dc/elements/1.1/'}
    title_el = root.find('.//dc:title', ns)
    if title_el is None or not title_el.text:
        print("タイトルが取得できませんでした。")
        sys.exit(1)

    return sanitize_filename(title_el.text.strip())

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

def rename_epub(input_file):
    output_title = get_title_from_epub(input_file)

    dir_name = os.path.dirname(os.path.abspath(input_file))
    new_path = os.path.join(dir_name, output_title + ".epub")
    os.rename(input_file, new_path)

    print(f"✅ リネーム完了: {output_title}.epub")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python rename_epub.py <input.epub>")
        sys.exit(1)

    input_file = sys.argv[1]

    if not os.path.isfile(input_file):
        print(f"指定されたファイル {input_file} が見つかりません。")
        sys.exit(1)

    rename_epub(input_file)
