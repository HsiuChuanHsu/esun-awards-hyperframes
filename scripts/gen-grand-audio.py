"""合成頒獎揭曉號角和第一名倒數音效。
執行：python3 scripts/gen-grand-audio.py → assets/audio/
  fanfare-hit.wav     揭曉瞬間的銅管大和弦＋定音鼓＋鈸
  countdown-roll.wav  第一名 3、2、1 倒數的定音鼓滾奏
背景音樂統一使用 Corporate Orchestral，由 prepare-corporate-audio.py 製作循環音軌。"""
import numpy as np, wave, os
SR = 44100
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'audio')
rng = np.random.default_rng(2026)

def midi(n): return 440.0 * 2 ** ((n - 69) / 12)
def tt(d): return np.arange(int(SR * d)) / SR
def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def hp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fc / np.maximum(f, 1)) ** 4); return np.fft.irfft(X, len(x))
def env(d, a, r, s=1.0):
    t = tt(d); e = np.minimum(1, t / a) * s
    rel = np.clip((d - t) / r, 0, 1); return e * rel

def brass(f, d, amp=1.0, att=0.05, rel=0.18, nh=14, vib=0.004):
    t = tt(d); out = np.zeros_like(t)
    for det in (-0.0025, 0, 0.0028):
        fi = f * (1 + det) * (1 + vib * np.sin(2 * np.pi * 5.3 * t) * np.minimum(1, t / 0.35))
        ph = 2 * np.pi * np.cumsum(fi) / SR
        for n in range(1, nh + 1):
            if f * n > 9000: break
            bright = 1 - np.exp(-t / (att * (0.6 + 0.35 * n)))
            out += (1 / n ** 1.15) * bright * np.sin(n * ph)
    return out * env(d, att, rel) * amp / 3

def timp(f, d=1.6, amp=1.0):
    t = tt(d)
    x = np.sin(2 * np.pi * f * t * (1 - 0.02 * np.exp(-t * 8))) * np.exp(-t * 2.6)
    x += 0.5 * np.sin(2 * np.pi * f * 1.504 * t) * np.exp(-t * 4) + 0.3 * np.sin(2 * np.pi * f * 1.98 * t) * np.exp(-t * 6)
    x += 0.4 * lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 30)
    return x * np.minimum(1, t * 800) * amp

def crash(d=2.6, amp=1.0):
    t = tt(d); n = hp(rng.standard_normal(len(t)), 4500)
    return n * np.exp(-t * 1.7) * np.minimum(1, t * 300) * amp

def reverb_ir(d=2.2):
    t = tt(d); ir = rng.standard_normal(len(t)) * np.exp(-t / 0.55)
    ir = lp(ir, 5000); ir[0] = 0; return ir / np.sqrt(np.sum(ir ** 2))

IR = reverb_ir()
def lin_reverb(x, wet=0.3):
    n = len(x) + len(IR); X = np.fft.rfft(x, n, axis=0); Hf = np.fft.rfft(IR, n)
    y = np.fft.irfft(X * Hf[:, None], n, axis=0); out = np.zeros((n, 2)); out[:len(x)] += x * (1 - wet * 0.4); out += wet * y; return out

def add(buf, ev, at, pan=0.5, circular=True):
    i0 = int(round(at * SR)); idx = np.arange(len(ev)) + i0
    if circular: idx %= len(buf)
    else:
        keep = idx < len(buf); idx = idx[keep]; ev = ev[keep]
    np.add.at(buf[:, 0], idx, ev * (1 - pan) * 2 ** 0.5 * 0.7071 * 1.0)
    np.add.at(buf[:, 1], idx, ev * pan * 2 ** 0.5 * 0.7071 * 1.0)

def save(name, x, tile=1):
    x = np.tile(x, (tile, 1)); x = x / (np.max(np.abs(x)) or 1) * 0.89
    with wave.open(os.path.join(OUT, name), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print('✓', name, round(len(x) / SR, 2), 's')

# ── 揭曉瞬間：銅管大和弦 ──
d = 4.0; buf = np.zeros((int(SR * d), 2))
for k, n in enumerate([46, 53, 58, 62, 65, 70, 74, 77]):
    add(buf, brass(midi(n), 2.6, 0.55 + 0.05 * k, att=0.03, rel=1.2, nh=16), 0, 0.15 + 0.1 * k, circular=False)
add(buf, timp(midi(34), 2.2, 2.0), 0, 0.5, circular=False)
add(buf, timp(midi(46), 2.0, 1.2), 0, 0.5, circular=False)
add(buf, crash(3.8, 0.55), 0, 0.5, circular=False)
x = lin_reverb(buf, 0.35)[: int(SR * 4.5)]
x *= np.minimum(1, (len(x) - np.arange(len(x))) / (SR * 0.6))[:, None]
save('fanfare-hit.wav', x)

# ── 第一名倒數：定音鼓滾奏，每秒一記重擊 ──
d = 3.0; buf = np.zeros((int(SR * d), 2))
for k in range(3):
    add(buf, timp(midi(41 + 2 * k), 1.0, 1.6), k, 0.5, circular=False)
for b in np.arange(0, 3, 0.0625):
    add(buf, timp(midi(46), 0.35, 0.1 + 0.45 * (b / 3) ** 2), b, 0.5, circular=False)
add(buf, crash(1.2, 0.15) * np.linspace(0, 1, int(SR * 1.2)) ** 2, 1.8, 0.5, circular=False)
x = lin_reverb(buf, 0.3)[: int(SR * 3.0)]
save('countdown-roll.wav', x)
