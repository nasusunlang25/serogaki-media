# 3D版の制作キット(2027-01-01〜)
参考(@doctor_curses)の「体が透けて臓器・血管が光る」表現を、自作の3Dモデルで作る。外部の素材・有料サービスは使っていない。
- `model.py` … 造形(体・心臓・脳・先生A)。`models/*.glb` を作り直すときだけ実行(要 `pip install scikit-image trimesh`)
- `scene.js` … 3D場面と文字の重ね描き。直したら `npx esbuild scene.js --bundle --format=iife --outfile=bundle.js`
- `demo3d.py` … 見本の構成(1コマごとの状態 state(t) を作る)。新しい回はこれをコピーして `yoruXX.py` にする
```
../kit/setup.sh                    # 声
npm install                        # three / esbuild
python3 ../kit/tts_cloud.py episodes/demo3d.json work/demo3d_voice.wav work/demo3d_timing.json
python3 ../kit/tighten.py work/demo3d_voice.wav work/demo3d_timing.json work/demo3d_voice_t.wav work/demo3d_timing_t.json
python3 demo3d.py stills 1 5 9 12  # work/s0.jpg … を目で確認
python3 demo3d.py video            # work/demo3d_final.mp4。1秒ぶんに約20秒(40秒の動画で約13分)。10分を超えるときは裏で実行する
```
state(t) の主な項目: cam/look/rot(カメラ・体の向き)、bg/glow(色: 青=通常、赤=悪い、緑=良い)、heart/vessel/brain/clog(光り方・流れ)、doc(mouth/expr/blink/point)、text({ }で囲むとピンク)、ring(円グラフ)、src(出典)
