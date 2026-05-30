import os
import sys
import tempfile
import shutil
import zipfile
from pathlib import Path
from bs4 import BeautifulSoup

IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'}


def find_in_files(x, files):
    for f in files:
        if x in str(f):
            return f
    return None


def sanitize_filename(filename):
    table = str.maketrans({
        '/': '／', '\\': '￥', ':': '：', '|': '｜', '*': '＊',
        '（': ' (', '）': ')', '(': ' (',
        '１': '1', '２': '2', '３': '3', '４': '4', '５': '5',
        '６': '6', '７': '7', '８': '8', '９': '9', '０': '0',
    })
    return filename.translate(table)


def find_first_html(files):
    for ext in (".html", ".xhtml"):
        found = find_in_files(ext, files)
        if found:
            return found
    return None


def get_title_from_html(html_path):
    content = html_path.read_text(encoding="utf-8")
    soup = BeautifulSoup(content, "html.parser")
    tag = soup.find("meta", attrs={"name": "DC.title"})
    title = tag.get("content") if tag else html_path.stem
    return sanitize_filename(title)


def analyze_html(html_path):
    """next page href と current page img src を返す"""
    content = html_path.read_text(encoding="utf-8")
    soup = BeautifulSoup(content, "html.parser")
    next_a = soup.find("a", class_="calibreANext")
    next_href = next_a.get("href") if next_a else None
    img = soup.find("img")
    img_src = img.get("src") if img else None
    return next_href, img_src


def is_html_traversal_mode(tmpdir):
    """OEBPS フォルダ + HTML ファイルが存在するかで判定（ネスト構造にも対応）"""
    oebps_dirs = list(tmpdir.glob("**/OEBPS"))
    for oebps in oebps_dirs:
        if oebps.is_dir():
            htmls = list(oebps.glob("*.html")) + list(oebps.glob("*.xhtml"))
            if htmls:
                return True
    return False


def collect_images_by_html(files, first_html):
    """HTML の calibreANext リンクを辿って (画像パス, 出力ファイル名) リストを作成"""
    output_list = []
    cnt_len = len(str(len(files)))
    cnt = 1

    next_html_name, _ = analyze_html(first_html)
    while next_html_name is not None:
        html_path = find_in_files(next_html_name, files)
        next_html_name, img_name = analyze_html(html_path)
        img_path = find_in_files(img_name, files)
        if img_path is None:
            continue
        ext = img_path.suffix
        new_name = f"image-{str(cnt).zfill(cnt_len)}{ext}"
        output_list.append((img_path, new_name))
        cnt += 1

    # cover（表紙）は先頭に挿入
    cover = next(
        (f for f in files if "cover" in f.name.lower() and f.suffix.lower() in IMAGE_EXTS),
        None,
    )
    if cover:
        output_list.insert(0, (cover, cover.name))

    return output_list


def convert_html_order(input_path, output_ext):
    """HTML リンクを辿った順序で再パック"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        with zipfile.ZipFile(input_path, 'r') as zf:
            zf.extractall(tmpdir)

        files = list(tmpdir.glob("**/*"))
        first_html = find_first_html(files)
        if first_html is None:
            print("エラー: HTML ファイルが見つかりません。")
            sys.exit(1)

        output_title = get_title_from_html(first_html)
        image_list = collect_images_by_html(files, first_html)

        output_path = Path(input_path).parent / f"{output_title}.{output_ext}"
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as out_zip:
            for src, name in image_list:
                out_zip.write(src, name)

        print(f"✅ 出力完了 (HTML順): {output_path}")


def rename_filename_order(input_path, output_ext):
    """ファイル名順のためタイトル取得のみ行い、zip をそのままリネーム"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        with zipfile.ZipFile(input_path, 'r') as zf:
            zf.extractall(tmpdir)

        files = list(tmpdir.glob("**/*"))
        first_html = find_first_html(files)
        if first_html is None:
            print("エラー: HTML ファイルが見つかりません。")
            sys.exit(1)

        output_title = get_title_from_html(first_html)

    output_path = Path(input_path).parent / f"{output_title}.{output_ext}"
    os.rename(input_path, output_path)
    print(f"✅ リネーム完了 (ファイル名順): {output_path}")


def convert2cbz(input_path, output_ext="cbz"):
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        with zipfile.ZipFile(input_path, 'r') as zf:
            zf.extractall(tmpdir_path)

        if is_html_traversal_mode(tmpdir_path):
            # print("モード: HTML リンク辿り (OEBPS 構造を検出)")
            convert_html_order(input_path, output_ext)
        else:
            # print("モード: ファイル名順 (OEBPS 構造なし)")
            rename_filename_order(input_path, output_ext)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python zip2cbz.py <input.zip|epub> [cbz|zip]")
        sys.exit(1)

    input_file = sys.argv[1]
    ext = sys.argv[2] if len(sys.argv) > 2 else "cbz"

    if not os.path.isfile(input_file):
        print(f"指定されたファイル {input_file} が見つかりません。")
        sys.exit(1)

    convert2cbz(input_file, ext)
