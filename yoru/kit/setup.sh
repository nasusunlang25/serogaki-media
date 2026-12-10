#!/bin/bash
# 夜の保健体育の制作環境を入れる(VOICEVOXはセロガキのsetup.shを流用)。自動実行の最初に1回。
set -e
KIT="$(cd "$(dirname "$0")" && pwd)"
bash "$KIT/../../kit/setup.sh"
pip install --break-system-packages -q pycairo numpy pillow
fc-list | grep -q "Noto Sans CJK JP" || echo "WARNING: Noto Sans CJK JP font not found"
mkdir -p "$KIT/work"
echo yoru setup ok
