"""Checks one edit to a Markdown guide against the rules a reviewer kept finding by hand.

Usage: python3 -I check_edit.py BEFORE.md AFTER.md [LEDGER.json]
Prints only failures, each with its line: a new or changed sentence over 25 words; a pointer to a later
section; a numbered section or subsection heading with no italic why line under it, or one that still starts
with the old "Why this step:" label; an answer under
"Logical questions" that names a section or an exercise; with a claims ledger, a new decimal number that no
ledger entry holds. Exit code 1 when any failure is found, 0 otherwise.
"""
import difflib, json, re, sys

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
        if not re.match(r'\*[^*\s].*\*\s*$', nxt):
            fails.append(f'line {n + 1}: heading without an italic why line: {line[:60]}')
        elif nxt.startswith('*Why this step:'):
            fails.append(f'line {n + 1}: why line still has the "Why this step:" label: {nxt[:60]}')

q = next((i for i, l in enumerate(after) if l.startswith('## Logical questions')), None)
if q is not None:
    for n in range(q + 1, len(after)):
        if after[n].startswith('## '):
            break
        if not after[n].startswith('**') and re.search(r'\bsection \d|\bExercise\b|\b(II|III)\.\d', after[n]):
            fails.append(f'line {n + 1}: an answer names a section or an exercise')

if len(sys.argv) > 3:
    # A section number, a version or an arXiv id is not a claim, so a number after such a label is left out.
    decimal = re.compile(r'(?<![\w.])(?<!§ )(?<![Ss]ection )(?<!Part )(?<!Figure )(?<!Table )(?<!Exercise )(?<!arXiv:)\d+\.\d+(?![\w.]*\d)')
    known = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', json.dumps(json.load(open(sys.argv[3], encoding='utf-8'))))]
    old = set(decimal.findall('\n'.join(before)))
    for n in sorted(changed):
        text = '' if after[n].startswith('#') else re.sub(r'\]\([^)]*\)', ']', after[n])
        for x in dict.fromkeys(decimal.findall(text)):
            if x not in old and not any(round(k, len(x.split('.')[1])) == float(x) for k in known):
                fails.append(f'line {n + 1}: {x} is new and no ledger entry holds it')
                old.add(x)   # report each number once

print('\n'.join(fails) if fails else 'no failures')
sys.exit(1 if fails else 0)
