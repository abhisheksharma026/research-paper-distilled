"""Turns a storyboard's narration lines into one WAV per sentence, plus the manifest the scene and check_audio.py read.

Usage: python3 -I make_narration.py LINES.json OUT_DIR [--voice NAME] [--rate WORDS_PER_MINUTE] [--manifest-only]
LINES.json is a list of {"beat": N, "say": "text to speak", "cap": "caption text"}. "say" spells symbols as words
("sigma", "minus 0.5"); "cap" shows them ("σ", "−0.5"). Writes OUT_DIR/narration/sNN.wav and OUT_DIR/manifest.json,
which adds "audio" and "seconds" to each line. Speaks with macOS `say` (the system voice unless --voice is given).
On another system, write the WAVs with any text-to-speech engine under the same names, then use --manifest-only.
"""
import glob, json, os, shutil, subprocess, sys

args = sys.argv[1:]
def option(name, default):
    if name not in args:
        return default
    at = args.index(name)
    value = args[at + 1]
    del args[at:at + 2]
    return value
voice, rate = option('--voice', None), option('--rate', '170')
manifest_only = '--manifest-only' in args
if manifest_only:
    args.remove('--manifest-only')
lines_path, out = args[:2]
lines = json.load(open(lines_path, encoding='utf-8'))
os.makedirs(os.path.join(out, 'narration'), exist_ok=True)
if not manifest_only:
    if not shutil.which('say'):
        sys.exit('macOS `say` not found: write narration/sNN.wav with another engine, then rerun with --manifest-only')
    for old in glob.glob(os.path.join(out, 'narration', 's[0-9][0-9].wav')):
        os.remove(old)

for i, line in enumerate(lines, 1):
    rel = f'narration/s{i:02d}.wav'
    path = os.path.join(out, rel)
    if not manifest_only:
        cmd = ['say', '-r', rate, '--file-format=WAVE', '--data-format=LEI16@22050', '-o', path, line['say']]
        if voice:
            cmd[1:1] = ['-v', voice]
        subprocess.run(cmd, check=True)
    probe = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                           capture_output=True, text=True, check=True)
    line.update(audio=rel, seconds=round(float(probe.stdout), 2))

json.dump(lines, open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
total = sum(line['seconds'] + 0.4 for line in lines)
print(f'{len(lines)} sentences, {total:.1f} s with a 0.4 s gap after each')
