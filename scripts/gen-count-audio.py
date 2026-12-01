"""合成「募資金額跑分」的計數音效（原創，無授權問題）。
執行：python3 scripts/gen-count-audio.py → assets/audio/count-ticker.wav
時間要和 compositions/fundraise.html 的 COUNT_START / LOCK 表一致（音檔 0 秒 = 跑分開始）。"""
import numpy as np, wave, os
SR = 44100
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'audio')
rng = np.random.default_rng(12)

COUNT_START = 1.8
LOCK = [10.0] + [3.4 + 0.5 * (10 - k) for k in range(11)]   # 第 1 名 … 第 12 名停下的時間（段落內秒數）
LOCK = [t - COUNT_START for t in LOCK]
DUR = LOCK[0] + 1.6
N = int(SR * DUR)
buf = np.zeros(N)

def add(ev, at):
    i = int(at * SR); j = min(N, i + len(ev)); buf[i:j] += ev[: j - i]
def t_(d): return np.arange(int(SR * d)) / SR

# 數字跳動的滴答聲：還在跑的名次越多越密，音高隨時間上升
t = 0.0
while t < LOCK[0]:
    running = sum(1 for L in LOCK if L > t)
    f = 1500 + 1100 * (t / LOCK[0])
    tt = t_(0.03)
    tick = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 260) + 0.25 * rng.standard_normal(len(tt)) * np.exp(-tt * 500)
    add(tick * (0.18 + 0.32 * (running / 12) ** 0.5), t)
    t += 1 / (10 + 12 * running / 12) if running > 1 else 1 / 14 + 0.05 * (t - LOCK[1]) / (LOCK[0] - LOCK[1])

# 每個名次停下時的「叮」：第 12 名最低，往上爬音階
scale = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]
for r in range(12, 1, -1):
    note = 64 + scale[12 - r]
    f = 440 * 2 ** ((note - 69) / 12)
    tt = t_(0.5)
    ev = sum((0.55 ** k) * np.sin(2 * np.pi * f * (k + 1) * tt) for k in range(3)) * np.exp(-tt * 9) * np.minimum(1, tt * 500)
    add(ev * 0.55, LOCK[r - 1])

# 第 1 名停下：低音重擊 + 金色和弦
tt = t_(1.6)
fk = 40 + 80 * np.exp(-tt * 22)
boom = np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tt * 4)
chord = sum(np.sin(2 * np.pi * 440 * 2 ** (n / 12) * tt) for n in [0, 4, 7, 12, 16]) * np.exp(-tt * 2.6) * np.minimum(1, tt * 300)
add(boom * 1.1 + chord * 0.35, LOCK[0])

buf = buf / np.max(np.abs(buf)) * 0.89
x = np.stack([buf, buf], 1)
with wave.open(os.path.join(OUT, 'count-ticker.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype('<i2').tobytes())
print('ok', round(DUR, 2), 's')
