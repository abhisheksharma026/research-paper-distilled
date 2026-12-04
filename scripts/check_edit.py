"""Checks one edit to a Markdown guide against the rules a reviewer kept finding by hand.

Usage: python3 -I check_edit.py BEFORE.md AFTER.md
Prints only failures, each with its line: a new or changed sentence over 25 words; a pointer to a later
section; a numbered section or subsection heading with no "Why this step" line under it; an answer under
"Logical questions" that names a section or an exercise. Exit code 1 when any failure is found, 0 otherwise.
"""
import difflib, re, sys

before = open(sys.argv[1], encoding='utf-8').read().split('\n')
after = open(sys.argv[2], encoding='utf-8').read().split('\n')
fails = []

def words(sentence):
    # Math counts as one word, so a formula does not make a sentence look long.
    s = re.sub(r'\$\$.*?\$\$|\$[^$]*\$', ' X ', sentence)
    return len(re.sub(r'[*_`>|#]', ' ', s).split())

changed = set()
for tag, _, _, j1, j2 in difflib.SequenceMatcher(None, before, after, autojunk=False).get_opcodes():
    if tag != 'equal':
        changed.update(range(j1, j2))

section = 0
for n, line in enumerate(after):
    m = re.match(r'## (\d+)\. ', line)
    if m:
        section = int(m[1])
    if line.startswith('## Sources'):
        break
    for ref in re.findall(r'\bsection (\d+)', line):
        if int(ref) > section:
            fails.append(f'line {n + 1}: points to a later section ({ref})')
    if re.search(r'\b(the next sections?|see below|as shown below|before we (build|write)|we will see)\b', line, re.I):
        fails.append(f'line {n + 1}: points forward in words')
    if n in changed and line.strip() and not line.startswith(('|', '$$', '```', '<')):
        for s in re.split(r'(?<=[.!?])\s+(?=[A-Z(“"*$])', line):
            if words(s) > 25:
                fails.append(f'line {n + 1}: sentence of {words(s)} words: {s[:80]}')
    if re.match(r'##+ ', line) and re.match(r'##+ (\d+\.|[A-Z])', line):
        nxt = next((l for l in after[n + 1:n + 4] if l.strip()), '')
        if not nxt.startswith('*Why'):
            fails.append(f'line {n + 1}: heading without a "Why this step" line: {line[:60]}')

q = next((i for i, l in enumerate(after) if l.startswith('## Logical questions')), None)
if q is not None:
    for n in range(q + 1, len(after)):
        if after[n].startswith('## '):
            break
        if not after[n].startswith('**') and re.search(r'\bsection \d|\bExercise\b|\b(II|III)\.\d', after[n]):
            fails.append(f'line {n + 1}: an answer names a section or an exercise')

print('\n'.join(fails) if fails else 'no failures')
sys.exit(1 if fails else 0)
