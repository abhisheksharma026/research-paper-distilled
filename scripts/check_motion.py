"""Fails a rendered clip that shows a still picture for too long, which a viewer reads as a frozen video.

Usage: python3 -I check_motion.py VIDEO [--max SECONDS] [--skip-end SECONDS]
Samples the video 4 times a second at 160x90 in grey, and counts a sample as still when no pixel changed by more
than 8 grey levels since the previous sample. Comparing samples a quarter-second apart, rather than adjacent frames,
counts a small dot moving slowly as motion at any frame rate. Prints every still stretch longer than --max seconds
(default 2.0), measured to the nearest 0.25 s. The last --skip-end seconds (default 0) are ignored, for a deliberate
final hold or a fade to black. Exit code 1 when any still stretch is too long.
"""
import subprocess, sys

RATE, W, H, LEVELS = 4, 160, 90, 8

args = sys.argv[1:]
def option(name, default):
    if name not in args:
        return default
    at = args.index(name)
    value = float(args[at + 1])
    del args[at:at + 2]
    return value
limit, skip_end = option('--max', 2.0), option('--skip-end', 0.0)
video = args[0]

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vf', f'fps={RATE},scale={W}:{H},format=gray',
                      '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
size = W * H
frames = [raw[i:i + size] for i in range(0, len(raw) - size + 1, size)]
length = len(frames) / RATE

def moved(a, b):
    return any(abs(x - y) > LEVELS for x, y in zip(a, b))

stills, run_start = [], None
for i in range(1, len(frames) + 1):
    still = i < len(frames) and not moved(frames[i - 1], frames[i])
    if still and run_start is None:
        run_start = i - 1
    elif not still and run_start is not None:
        # A run that lasts to the end of the clip ends at the clip's end, not at its last sample.
        stills.append((run_start / RATE, (i if i == len(frames) else i - 1) / RATE))
        run_start = None

failures = 0
for start, end in stills:
    end = min(end, length - skip_end)
    if end - start > limit:
        failures += 1
        print(f'still from {start:6.2f} s to {end:6.2f} s ({end - start:.2f} s)')
print(f'{failures} still stretch(es) over {limit:.1f} s in {length:.1f} s' if failures
      else f'no still stretch over {limit:.1f} s in {length:.1f} s')
sys.exit(1 if failures else 0)
