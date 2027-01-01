"""ナレーションの音量から口パク(0/0.5/1)を1コマごとに作る。"""
import wave
import numpy as np


def envelope(wav_path, fps=30):
    w = wave.open(wav_path, "rb")
    n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
    raw = w.readframes(n); w.close()
    dt = {1: np.int8, 2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dtype=dt).astype(np.float32)
    if ch > 1: x = x.reshape(-1, ch).mean(axis=1)
    hop = sr / fps
    frames = int(len(x) / hop) + 1
    rms = np.array([np.sqrt(np.mean(x[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-9) if int(i * hop) < len(x) else 0.0
                    for i in range(frames)])
    ref = np.percentile(rms[rms > 0], 95) if (rms > 0).any() else 1.0
    v = np.clip(rms / ref, 0, 1)
    out = np.where(v > 0.55, 1.0, np.where(v > 0.18, 0.5, 0.0))
    # 1コマだけのパタつきを抑える
    for i in range(1, len(out) - 1):
        if out[i - 1] == out[i + 1] != out[i]: out[i] = out[i - 1]
    return out.tolist()
