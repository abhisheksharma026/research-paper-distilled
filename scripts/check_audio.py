"""Checks that every narration sentence made it into a rendered clip: present, whole, in order, not overlapping.

Usage: python3 -I check_audio.py MANIFEST.json MIX [--lead SECONDS]
MANIFEST is the list make_narration.py writes; each entry has "audio" (a WAV path relative to the manifest)
and "seconds". MIX is the uncompressed mix Manim writes beside the video
(media/videos/<file>/<quality>/<Scene>.wav). A video file also works, but its compressed audio matches less well.
Each sentence is searched for from where the previous one ended, so a deliberate pause is not a failure.
Prints one row per sentence. Exit code 1 when a sentence is missing, cut, or starts before the previous one ends.
"""
import array, json, math, os, subprocess, sys

RATE, STEP = 8000, 0.05        # 50 ms envelope windows
MATCH, KEPT = 0.75, 0.8        # healthy sentences scored 0.81 to 1.00; dropped ones at most 0.42
MAX_PAUSE = 8.0                # a sentence starting later than this after the previous one counts as missing

def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(RATE), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    samples = array.array('h'); samples.frombytes(raw[:len(raw) // 2 * 2])
    return samples

def envelope(x):
    # Loudness (root mean square) of each 50 ms window, on a 0 to 1 scale.
    n = int(RATE * STEP)
    return [math.sqrt(sum(v * v for v in x[j:j + n]) / n) / 32768 for j in range(0, len(x) - n + 1, n)]

def corr(a, b):
    # Pearson correlation; None when either side is flat, such as digital silence.
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    da, db = [v - ma for v in a], [v - mb for v in b]
    sa, sb = math.sqrt(sum(v * v for v in da)), math.sqrt(sum(v * v for v in db))
    return None if sa == 0 or sb == 0 else sum(x * y for x, y in zip(da, db)) / (sa * sb)

args = sys.argv[1:]
lead = 0.0
if '--lead' in args:
    at = args.index('--lead')
    lead = float(args[at + 1])
    del args[at:at + 2]
manifest_path, mix_path = args[:2]
manifest = json.load(open(manifest_path, encoding='utf-8'))
base = os.path.dirname(os.path.abspath(manifest_path))
mix = envelope(load(mix_path))
cursor, prev_start, prev_end, failures = lead, None, None, 0
print(' #   start  gap-before  match  kept  verdict')
for i, entry in enumerate(manifest, 1):
    src = envelope(load(os.path.join(base, entry['audio'])))
    # Search from just after the previous sentence's start, so an early start shows as an overlap.
    first = cursor - 1.0 if prev_start is None else prev_start + 0.1
    lo, hi = max(0, int(first / STEP)), min(len(mix) - len(src), int((cursor + MAX_PAUSE) / STEP))
    best, k = -1.0, None
    for j in range(lo, hi + 1):
        score = corr(mix[j:j + len(src)], src)
        if score is not None and score > best:
            best, k = score, j
    if k is None:
        print(f'{i:2d}        -           -      -     -  missing (no audio near {cursor:.2f} s)')
        failures += 1; cursor += entry['seconds'] + 0.4; continue
    start = k * STEP
    loud = max(src)
    speech = [(m, v) for m, v in zip(mix[k:k + len(src)], src) if v > 0.2 * loud]
    kept = sum(m > 0.3 * v for m, v in speech) / len(speech)
    gap = None if prev_end is None else start - prev_end
    verdict = 'ok'
    if gap is not None and gap < -0.1 and best >= 0.5:
        verdict = f'overlaps sentence {i - 1}'
    elif best < MATCH or kept < KEPT:
        verdict = 'missing or cut'
    failures += verdict != 'ok'
    gap_text = '-' if gap is None else f'{gap:+.2f}'
    print(f'{i:2d}  {start:7.2f}  {gap_text:>10}  {best:5.2f}  {kept:4.2f}  {verdict}')
    if verdict == 'missing or cut':
        # A wrong match must not move the search: look for the next sentence where the plan puts it.
        prev_start, prev_end = None, None
        cursor += entry['seconds'] + 0.4
        continue
    prev_start, prev_end = start, start + entry['seconds']
    cursor = prev_end + 0.4
print(f'{failures} sentence(s) failed' if failures else 'all sentences present, whole and in order')
sys.exit(1 if failures else 0)
