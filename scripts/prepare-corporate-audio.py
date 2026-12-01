"""Prepare a seamless 30-second HyperFrames bed from the selected Pixabay track.

Run after placing fatbunny-corporate-orchestral-487108.mp3 in the project root.
Requires ffmpeg. The 30-second loop is tiled twice for cue playback.
"""
import array
import os
import subprocess
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, 'fatbunny-corporate-orchestral-487108.mp3')
LOOP_OUT = os.path.join(ROOT, 'assets', 'audio', 'corporate-orchestral-loop-30s.wav')
OUT = os.path.join(ROOT, 'assets', 'audio', 'corporate-orchestral-loop-60s.wav')
SAMPLE_RATE = 44100
CHANNELS = 2
LOOP_SECONDS = 30
REPEATS = 2
CROSSFADE_SECONDS = 0.12
SECTION_START = 16

if not os.path.isfile(SOURCE):
    raise SystemExit(f'Missing source track: {SOURCE}')

raw = subprocess.check_output([
    'ffmpeg', '-v', 'error', '-ss', str(SECTION_START), '-i', SOURCE,
    '-t', str(LOOP_SECONDS), '-f', 's16le', '-acodec', 'pcm_s16le',
    '-ar', str(SAMPLE_RATE), '-ac', str(CHANNELS), 'pipe:1',
])
samples = array.array('h')
samples.frombytes(raw)
if len(samples) != SAMPLE_RATE * LOOP_SECONDS * CHANNELS:
    raise SystemExit('ffmpeg returned an unexpected number of audio samples')

# Blend the end into the beginning to avoid a click on the 30-second music loop.
fade_frames = int(SAMPLE_RATE * CROSSFADE_SECONDS)
loop_frames = SAMPLE_RATE * LOOP_SECONDS
for frame in range(fade_frames):
    tail = loop_frames - fade_frames + frame
    head = frame
    fade_in = frame / fade_frames
    fade_out = 1 - fade_in
    for channel in range(CHANNELS):
        ti, hi = tail * CHANNELS + channel, head * CHANNELS + channel
        samples[ti] = round(samples[ti] * fade_out + samples[hi] * fade_in)

# Start immediately after the blended head portion so the final blended sample
# meets the next loop's first sample continuously.
offset = fade_frames * CHANNELS
samples = samples[offset:] + samples[:offset]

os.makedirs(os.path.dirname(OUT), exist_ok=True)
payload = samples.tobytes()
for path, repeats in ((LOOP_OUT, 1), (OUT, REPEATS)):
    with wave.open(path, 'wb') as wav:
        wav.setnchannels(CHANNELS)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(payload * repeats)
print(f'Prepared {LOOP_OUT} ({LOOP_SECONDS}s loop) and {OUT} ({LOOP_SECONDS * REPEATS}s tiled for HyperFrames)')
