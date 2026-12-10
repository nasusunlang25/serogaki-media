"""夜の保健体育 ナレーション生成(作業環境のVOICEVOX core・青山龍星)。Macもブラウザも不要。
事前に ../../kit/setup.sh を実行しておくこと。
使い方: python3 tts_cloud.py episodes/yoruXX.json work/yoruXX_voice.wav work/yoruXX_timing.json
出力の timing.json は yoru.py / tighten.py が読む形式(lines[start,end,sub], total)。
"""
import io, json, os, sys, wave
from pathlib import Path
import numpy as np
from voicevox_core.blocking import Onnxruntime, OpenJtalk, Synthesizer, VoiceModelFile

VV = Path(os.environ.get("VV_DIR", "/home/claude/vv"))
LEAD, GAP, TAIL = 0.5, 0.28, 2.2


def main(ep_path, out_wav, out_timing):
    ep = json.load(open(ep_path, encoding="utf-8"))
    style = ep["voice"].get("style", 13); speed = ep["voice"].get("speed", 1.15)
    ort = Onnxruntime.load_once(filename=str(next(VV.glob("voicevox_onnxruntime-linux-x64-*/lib/libvoicevox_onnxruntime.so*"))))
    syn = Synthesizer(ort, OpenJtalk(str(VV / "open_jtalk_dic_utf_8-1.11")))
    with VoiceModelFile.open(str(VV / "15.vvm")) as m:
        syn.load_voice_model(m)
    parts, lines, pos, sr = [], [], LEAD, 24000
    for ln in ep["lines"]:
        q = syn.create_audio_query(ln["text"], style)
        q.speed_scale = speed; q.pre_phoneme_length = 0.05; q.post_phoneme_length = 0.08
        wav = syn.synthesis(q, style)
        with wave.open(io.BytesIO(wav)) as w:
            sr = w.getframerate(); pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
        d = len(pcm) / sr
        lines.append(dict(start=round(pos, 3), end=round(pos + d, 3), sub=ln["sub"]))
        parts.append((pos, pcm)); pos += d + GAP
    total = pos - GAP + TAIL
    out = np.zeros(int(total * sr) + 1, dtype=np.int16)
    for s, pcm in parts:
        i = int(s * sr); out[i:i + len(pcm)] = pcm
    Path(out_wav).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(out.tobytes())
    json.dump(dict(total=round(total, 3), lines=lines), open(out_timing, "w"), ensure_ascii=False, indent=1)
    print(f"{len(lines)} lines, {total:.2f}s")


if __name__ == "__main__":
    main(*sys.argv[1:4])
