# 3D版の制作キット(2027-01-01〜)
参考(@doctor_curses)の「体が透けて臓器・血管が光る」表現を、自作の3Dモデルで作る。外部の素材・有料サービスは使っていない。
- `model.py` … 造形(体・心臓・脳・先生A)。`models/*.glb` を作り直すときだけ実行(要 `pip install scikit-image trimesh`)
- `scene.js` … 3D場面と文字の重ね描き。直したら `npx esbuild scene.js --bundle --format=iife --outfile=bundle.js`
- `lib3d.py` … 共通部品(字幕・カメラ・色・先生の動き・表紙・書き出し)。`yoru19.py`・`yoru20.py` が手本。新しい回は episodes/yoruXX.json と yoruXX.py を書く
```
../kit/setup.sh && npm install     # 声と three / esbuild(毎回最初に)
python3 yoruXX.py voice            # 声とタイミング
python3 yoruXX.py stills 1 5 9 12  # work/yoruXX_0.jpg … を目で確認(sheet.py で1枚に並べられる)
python3 yoruXX.py video            # 表紙・動画・音・投稿用(../videos, ../thumbs)まで全部。1秒ぶんに約20秒。裏で実行し、2本同時には動かさない
```
state(t) の主な項目: cam/look/rot(カメラ・体の向き)、bg/glow(色: 青=通常、赤=悪い、緑=良い)、heart/vessel/brain/clog(光り方・流れ)、doc(mouth/expr/blink/point)、text({ }で囲むとピンク)、ring(円グラフ)、src(出典)
見せ方の部品: ring(円)、bars(棒)、tags(札)、crowd(人を並べて「○人に1人」を見せる。数字の上に頭が重ならないよう look の y を上げて下げる)

## Buffer の予約(2027-01-01 時点)
動画は raw URL を直接渡せない。`upload_asset`(url に raw URL)で asset ID を受け取り、`create_post` の assets に {video:{id, metadata:{thumbnailOffset:0}}} で渡す。差し替えは `edit_post` に assets だけ渡す(時刻と文章はそのまま残る)。
