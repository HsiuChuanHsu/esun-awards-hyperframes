"""合成可無縫循環的掌聲（原創，無授權問題）。
執行：python3 scripts/gen-applause.py → assets/audio/applause-loop-20s.wav（4 秒循環 × 5）"""
import numpy as np, wave, os
SR = 44100; L = 4.0; N = int(SR * L)
rng = np.random.default_rng(11)
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'audio')

def bandpass(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4))
    return np.fft.irfft(X, len(x))

buf = np.zeros((N, 2))
for c in range(70):                      # 70 位鼓掌的人
    rate = rng.uniform(3.6, 5.6)         # 每秒拍手次數
    pan = rng.uniform(0.15, 0.85)
    lo, hi = rng.uniform(700, 1400), rng.uniform(2500, 5000)
    gain = rng.uniform(0.4, 1.0)
    clap_len = int(SR * rng.uniform(0.012, 0.03))
    t = np.arange(clap_len) / SR
    t0 = rng.uniform(0, 1 / rate)
    while t0 < L:
        n = rng.standard_normal(clap_len) * np.exp(-t * rng.uniform(140, 260)) * gain
        idx = (np.arange(clap_len) + int(t0 * SR)) % N   # 尾巴繞回開頭 → 無縫循環
        buf[idx, 0] += n * (1 - pan); buf[idx, 1] += n * pan
        t0 += 1 / rate * rng.uniform(0.85, 1.15)
for ch in range(2):
    buf[:, ch] = bandpass(buf[:, ch], 500, 6500)     # FFT 濾波本身是循環的，不破壞接縫
buf += 0.04 * np.stack([bandpass(rng.standard_normal(N), 200, 3000) for _ in range(2)], 1)
buf = buf / np.max(np.abs(buf)) * 0.8
x = np.tile(buf, (5, 1))
with wave.open(os.path.join(OUT, 'applause-loop-20s.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype('<i2').tobytes())
print('ok')
