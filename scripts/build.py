"""產生 index.html（主時間軸＋音訊）、live.html 的段落表、compositions/fundraise-yi.html。
改段落時間、配樂時才需要執行：python3 scripts/build.py
（改隊名、成員、金額只要改 data.js，不用執行這個。）"""
import os, re, json
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, s): open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(s)

# ── 第一頁募資跑分（xx.xx 億）＝ fundraise.html 換 id、改成億的顯示 ──
s = rd('compositions/fundraise.html')
s = s.replace('fr-', 'fy-').replace('fk-', 'fz-').replace('"fundraise"', '"fundraise-yi"')
s = s.replace('const MODE = "full";', 'const MODE = "yi";')
s = '<!-- 由 scripts/build.py 從 fundraise.html 自動產生，請改 fundraise.html 後重新執行 build.py -->\n' + s
wr('compositions/fundraise-yi.html', s)

# ── 畫面（composition）──
COMPS = [  # id, 檔名, 開始, 長度
    ('opening', 'opening', 0, 7), ('title', 'title', 7, 6.5), ('reveal', 'reveal', 13.5, 14.5),
    ('fundraise-yi', 'fundraise-yi', 28, 21), ('fundking-reveal', 'fundking-reveal', 49, 14.5),
    ('final-intro', 'final-intro', 63.5, 7), ('awards', 'awards', 70.5, 88), ('final-list', 'final-list', 158.5, 11), ('ending', 'ending', 169.5, 11),
]
TOTAL = 180.5

# ── 現場段落（start＝進場開始、hold＝停留開始、end＝停留結束）與配樂 ──
A = 70.5
CUES = [
    dict(label='開場', start=0, hold=3, end=7, bed='open', sfx=[]),
    dict(label='人氣王獎（懸念）', start=7, hold=9.5, end=13.5, bed='suspense', sfx=[('whoosh', 7, 0.7), ('hit-title', 7.45, 0.9)]),
    dict(label='揭曉人氣王＋慶祝', start=13.5, hold=16, end=28, bed='celebrate', applause=True, sfx=[('fanfare-hit', 13.5, 0.9), ('hit-reveal', 13.5, 0.5)]),
    dict(label='募資金額跑分（億元）', start=28, hold=38.5, end=42.5, bed='open', vol=0.45, sfx=[('whoosh', 28, 0.6), ('count-ticker', 29.8, 0.75)]),
    dict(label='募資王獎（懸念）', start=42.5, hold=45, end=49, bed='suspense', sfx=[('whoosh', 42.5, 0.7), ('hit-title', 43.2, 0.9)]),
    dict(label='揭曉募資王＋慶祝', start=49, hold=51.5, end=63.5, bed='celebrate', applause=True, sfx=[('fanfare-hit', 49, 0.9), ('hit-reveal', 49, 0.5)]),
    dict(label='最終排名揭曉', start=63.5, hold=66.5, end=70.5, bed='open', sfx=[('whoosh', 63.55, 0.8), ('fanfare-hit', 64, 0.85)]),
]
# 頒獎：與 compositions/awards.html 的 STAGES 一致（懸念 6.5 秒；揭曉 10.5 秒；第一名揭曉前多 3 秒倒數）
t = A
for name, cd in [('優勝（第五、六名）', False), ('第四名', False), ('第三名', False), ('第二名', False), ('第一名', True)]:
    s0, r0 = t, t + 6.5
    f0 = r0 + (3 if cd else 0); end = f0 + 10.5
    CUES.append(dict(label=name + '（懸念）', start=s0, hold=s0 + 2.5, end=r0, bed='suspense', sfx=[('whoosh', s0, 0.7), ('hit-title', s0 + 0.4, 0.9)]))
    sfx = [('fanfare-hit', f0, 1.0), ('hit-reveal', f0, 0.5)]
    if cd: sfx.insert(0, ('countdown-roll', r0, 1.0))
    CUES.append(dict(label=name + ('（倒數＋揭曉）' if cd else '（揭曉）'), start=r0, hold=f0 + 2.5, end=end, bed='celebrate', applause=True, sfx=sfx))
    t = end
CUES += [
    dict(label='最終完整排名', start=158.5, hold=161.5, end=169.5, bed='open', vol=0.5, sfx=[('whoosh', 158.5, 0.6), ('fanfare-hit', 158.8, 0.6)]),
    dict(label='結尾', start=169.5, hold=172.5, end=180.5, bed='celebrate', vol=0.45, sfx=[('chime', 169.7, 0.7)]),
]
assert abs(CUES[-1]['end'] - TOTAL) < 1e-6 and abs(t - 158.5) < 1e-6
for c in CUES: assert (c['end'] - c['hold']) % 4 == 0, c

# 背景壓暗程度
DIM = [(7, .9), (13.5, .25), (28, .55), (42.5, .9), (49, .25), (63.5, .7)]
for c in CUES[7:-2]:
    DIM.append((c['start'], .9 if '懸念' in c['label'] else .25))
DIM += [(158.5, .5), (169.5, .3)]

# Use one consistent music bed throughout; countdown, reveal fanfare, and applause remain separate effects.
AUDIO_LOOP_SECONDS = 30
BED_FILE = 'corporate-orchestral-loop-60s.wav'
BED_VOLUME = .38
SFX = {'whoosh': 1.3, 'hit-title': 2, 'hit-reveal': 2.45, 'fanfare-hit': 4.5, 'countdown-roll': 3.0, 'count-ticker': 9.8, 'chime': 2.5}
f = lambda x: ('%.3f' % x).rstrip('0').rstrip('.')
audio, n = [], 0
for i, c in enumerate(CUES):
    bs = c['start']; dur = c['end'] - bs
    # Align every cue to the same global music position so adjacent clips join seamlessly.
    m = bs % AUDIO_LOOP_SECONDS
    audio.append(f'      <audio id="bed-{i+1}" class="clip" src="assets/audio/{BED_FILE}" data-start="{f(bs)}" data-duration="{f(dur)}" data-media-start="{f(m)}" data-volume="{BED_VOLUME}" data-track-index="2"></audio>')
    if c.get('applause'):
        audio.append(f'      <audio id="applause-{i+1}" class="clip" src="assets/audio/applause-loop-20s.wav" data-start="{f(bs)}" data-duration="{f(dur)}" data-media-start="{f(m)}" data-volume="0.4" data-fade-in="0.8" data-track-index="3"></audio>')
    for k, (name, at, v) in enumerate(c['sfx']):
        audio.append(f'      <audio id="sfx-{i+1}-{k+1}" class="clip" src="assets/audio/{name}.wav" data-start="{f(at)}" data-duration="{f(SFX[name])}" data-volume="{v}" data-track-index="{4 + k}"></audio>')

comps = '\n'.join(f'      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{src}.html"\n           data-start="{f(st)}" data-duration="{f(du)}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>' for cid, src, st, du in COMPS)
table = '\n'.join(f'        {i+1:>2}. {c["label"]}：{f(c["start"])}–{f(c["end"])} 秒（停留 {f(c["hold"])}–{f(c["end"])}）' for i, c in enumerate(CUES))
index = f'''<!doctype html>
<html lang="zh-Hant">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <title>2026 Agent 基金經理人 頒獎典禮</title>
    <!-- 由 scripts/build.py 產生；隊名、成員、金額請改 data.js -->
    <script src="data.js"></script>
    <script>window.CEREMONY_TOTAL = {f(TOTAL)}; window.CEREMONY_BG_DIM = {json.dumps(DIM)};</script>
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #03101a; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <!--
      段落（秒）：
{table}
    -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{f(TOTAL)}" data-width="1920" data-height="1080">
      <div id="bg" data-composition-id="bg" data-composition-src="compositions/bg.html"
           data-start="0" data-duration="{f(TOTAL)}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
{comps}

      <!-- Corporate Orchestral 配樂（30 秒循環）與倒數／揭曉音效 -->
{chr(10).join(audio)}
    </div>
    <script>
      // 現場播放時由 live.html 獨立播放背景音樂，避免畫面停留循環時把音樂倒回。
      if (new URLSearchParams(location.search).has("live")) {{
        document.querySelectorAll('audio[id^="bed-"]').forEach((el) => {{ el.dataset.volume = "0"; }});
      }}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
wr('index.html', index)

live = rd('live.html')
cues_js = '    const CUES = [\n' + '\n'.join(f'      {{ label: "{c["label"]}", start: {f(c["start"])}, hold: {f(c["hold"])}, end: {f(c["end"])} }},' for c in CUES) + '\n    ];'
live = re.sub(r'    const CUES = \[.*?\n    \];', cues_js, live, flags=re.S)
wr('live.html', live)
print('✓ index.html、live.html（%d 段）、compositions/fundraise-yi.html，總長 %s 秒' % (len(CUES), f(TOTAL)))
