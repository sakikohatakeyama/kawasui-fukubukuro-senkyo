#!/bin/bash
# 商品ページのブロックをJPG（幅1000px）に書き出す
# 使い方: bash tools/export_blocks.sh "ブロックの高さ（スペース区切り）" 出力フォルダ
# 前提: kawasui-fukubukuro-senkyo フォルダを http://127.0.0.1:8768/ で配信していること
set -e
O="${2:?出力フォルダを指定}"; mkdir -p "$O"
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
T="$(mktemp -d)"
i=0
for h in $1; do i=$((i+1)); n=$(printf "%02d" $i)
  "$C" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --virtual-time-budget=8000 --window-size=1000,$h --screenshot="$T/b$n.png" "http://127.0.0.1:8768/${PAGE:-item.html}?x=$n#b$n" >/dev/null 2>&1
  sips -s format jpeg -s formatOptions 88 "$T/b$n.png" --out "$O/fukubukuro2027_$n.jpg" >/dev/null
done
echo "$i blocks -> $O"
