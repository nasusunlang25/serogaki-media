# 夜の保健体育 自動制作キット(Instagram @yoru_hokentaiiku)

1本 = `episodes/yoruXX.json`(台本・字幕・表紙の見出し) + `scenes.py` の場面関数 + `captions/yoruXX.txt`。

## 手順(作業環境で完結。Mac・ブラウザ不要)
```
./setup.sh                                   # VOICEVOX(青山龍星)・pycairo など。毎回最初に1回
python3 tts_cloud.py episodes/yoruXX.json work/yoruXX_voice.wav work/yoruXX_timing.json
python3 tighten.py work/yoruXX_voice.wav work/yoruXX_timing.json work/yoruXX_voice_t.wav work/yoruXX_timing_t.json
python3 yoru.py stills yoruXX work/yoruXX_timing_t.json 3 9 15 20   # 数コマ書き出して目で確認(必須)
python3 yoru.py video  yoruXX work/yoruXX_timing_t.json work/yoruXX_video.mp4
python3 yoru.py thumb  yoruXX work/yoruXX_timing_t.json work/yoruXX_thumb.png
python3 mix.py work/yoruXX_video.mp4 work/yoruXX_voice_t.wav work/yoruXX_final.mp4   # BGM・-14LUFS
```
投稿用には、表紙を最初の1コマ(1/30秒)に入れた版を作る(Buffer経由だと表紙画像を別に渡せないため):
```
ffmpeg -y -i work/yoruXX_final.mp4 -loop 1 -framerate 30 -t 0.0333 -i work/yoruXX_thumb.png -f lavfi -t 0.0333 -i anullsrc=r=48000:cl=stereo \
 -filter_complex "[1:v]scale=1080:1920,format=yuv420p,setsar=1,fps=30[c];[0:v]setsar=1,fps=30[m];[c][2:a][m][0:a]concat=n=2:v=1:a=1[v][a]" \
 -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart ../videos/yoruXX.mp4
```
Buffer では thumbnailOffset: 0。

## episodes/yoruXX.json
```
{"title": "...", "cover": ["見出し1行目(白)", "見出し2行目(ピンク)"],
 "voice": {"engine": "voicevox", "style": 13, "speed": 1.15},
 "lines": [{"sub": "字幕(\nで改行。1行は全角18字くらいまで)", "text": "読み上げ用(数字はひらがなで: じゅうごパーセント)"}, ...]}
```
6行前後。1行目は問いかけ、最後の行は「今日できる1つの行動」。長さは詰めた後で20〜25秒。

## 場面(scenes.py)
`SCENES["yoruXX"] = dict(labels=("上のコマの見出し", "下のコマの見出し"), draw=drawXX, thumb_t=lambda b: b.E(3))`
`drawXX(ctx, t, b)` に描く。`b.S(i)` / `b.E(i)` が i 行目の読み始め・読み終わり秒。動きはこのタイミングに合わせる。
- 画面 1080×1920。上のコマ y=0〜960、下のコマ y=960〜1920。字幕は境目(y≈960)に自動で出るので、y 870〜1050 には大事なものを置かない
- 使える部品: `figure()`(フラットイラストの人物。shirt=SHIRT_TOP(くすんだ色=よくない状態)/SHIRT_BOT(ピンク=良い状態)、POSES: neutral/proud/worried/deflate、hop() でジャンプ)、`lying()`/`bed()`(寝ている人)、`sitting()`/`chair()`、`gauge()`、`calendar()`、`clock()`、`moon()`、`stopwatch()`、`heart()`、`checkmark()`、`xmark()`、`thermometer()`、`cigarette()`、`bottle()`、`text()`、`rrect()`。時間の補間は `prog()`・`ease_out()`・`ease_io()`・`back_out()`
- 過去回の draw02〜draw10 を手本にする(グラフ・数字の伸び・人物の表情で見せる)
- 最後に場面全体を黒で覆って締める時は、alpha を 1 にして前の要素が透けないようにする

## 型
- 黒背景・人物はフラットイラスト(髪・顔・Tシャツ)。アクセントはピンク
- 上下2コマ: 上=よくある状態/思い込み、下=本当・良い状態
- **中央に文章を出さない。** 文字は数字・単位・ラベルだけ。実データでない図には「イメージ」と書く
- 声: VOICEVOX 青山龍星ノーマル(style 13)、speed 1.15、行間・読点の間は tighten.py で詰める
- 表紙: 見出し2行(白・ピンク)+その回の場面。サムネは毎回必ず作る

## ネタのルール
- 研究は一次情報(論文・大学の発表)をWeb検索で確認し、人数・年・雑誌・数字を裏取りする。根拠のない数字は使わない。小規模・観察研究はそう書く
- 直接的な性的表現・体の部位の絵は出さない(「アレ」「夜の元気」などに言い換え)。体位ネタはフォロワー1000人まで出さない
- 医療っぽい断言はしない。キャプションに「悩みが続く場合は泌尿器科へ」などの注意書き。サプリや薬を勧めない
- キャプション: 問い → 研究(誰が・何人・何年・雑誌) → 結果 → 今日からできること → 保存の呼びかけ → ※注意書き → 出典 → VOICEVOX:青山龍星 → ハッシュタグ10個(#夜の保健体育 を先頭)
- 過去回は topics.md に記録し、重ねない

## 新形式(yoru21 から。詳しくは ../REBRAND.md)
`SCENES["yoruXX"] = dict(layout="doctor", variant="A", draw=drawXX, thumb_t=..., cta="保存して見返してね")`
- 医師キャラ(doctor.py の A)は左下に自動で出る。口パクは work/yoruXX_voice_t.wav の音量から自動。表情は episodes の各行の `"expr"`
- drawXX は y 0〜1050 に描く(左下 x<480・y>1250 はキャラの場所)。字幕は y≈1150 に自動で出る
- 行数は増えてよい(30〜60秒)。labels(上下2コマの見出し)は使わない
- 確認用: `python3 demo_doctor.py`(7秒の見本が work/demo_doc.mp4 にできる)
