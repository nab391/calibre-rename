#!/bin/bash

for f in */*/*.epub; do
    name=${f##*/}
    cp "$f" "$name"
    python3 rename-epub.py "$name"
done

for f in */*/*.pdf; do
    name=${f##*/}
    cp "$f" "$name"
    python3 rename-pdf.py "$name"
done

for f in */*/*.zip; do
    name=${f##*/}
    cp "$f" "$name"
    python3 rename-zip.py "$name"
done

for f in *.cbz; do
    name=${f##*/}
    # cp "$f" "$name"
    python3 rename-comics.py "$name"
done
