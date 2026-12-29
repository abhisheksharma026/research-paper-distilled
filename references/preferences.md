# User preferences and the feedback loop

The skill's rules are defaults. Each user can change how their guides read, and the skill learns those changes from the user's own feedback. The user's files live only in `~/.config/research-paper-distilled/`, never in the skill's folder, so a shared copy of the skill carries none of them.

## The two files

- **The feedback log** (`feedback_log` in the config; default `feedback.md`). Every comment the user makes on a guide, one entry each.
- **The preferences** (`preferences` in the config; default `preferences.md`). The rules distilled from the log. Each has an id (P1, P2, ...), the rule in one or two sentences, its scope (every guide, or a kind of source), its status (`proposed`, `active` or `retired`), and the log entries it comes from.

## What a preference can change

A preference can change any style or layout default: the names of blocks, the order and shape of sections, the length of answers, the reading style, the layout of diagrams, the depth of a derivation. It cannot change a correctness rule: every number checked, every claim as strong as its source and no stronger, every quote verbatim, and the checks in `references/verification.md`. When an active preference conflicts with a default, the preference wins for that user. Say so once, at intake.

## The loop

1. **Load.** At intake, read the preferences. In the defaults line, name each active preference that changes a default: "P1: answers of at most three sentences".
2. **Apply.** Follow each active preference while writing, and check it at the verify step like any other rule.
3. **Capture.** When the user comments on a guide, during the build or after delivery, fix the guide at the place named, and change nothing else. Read `references/core.md` first. Work through the guide's parts: find the target in a section index (each heading with its line range; `grep -n '^##'` builds it), read the sections you need in one read per group of neighbouring sections, and edit the part or chunk file. Read the whole joined guide only when the edit spans it. Rebuild the other formats (the PDF, its build sources) only when the user asks. Then log one entry:

   ```
   ### N. <short name>
   - Where: <guide>, <section>: "<original text>"
   - Suggested: <the user's words>
   - Reason: <the user's reason, in their words where possible>
   - Applied: <what changed>
   - Rule: <the general rule it teaches, not the instance>
   - Kind: preference | quality
   - Status: logged
   ```

   `preference` is a matter of this user's taste: a name, a length, a tone, an order. `quality` is a defect that any reader would meet: a wrong number, a claim stronger than its source, a forward reference, an unreadable figure.
4. **Check the edit until it is clean.** Report an edit only when no confirmed finding is left open.
   - Run `scripts/check_edit.py BEFORE AFTER WORK/ledger-partN.json` first, and fix every failure it prints. Leave the ledger out only when the guide has none. When the edit changes a number, a quote or a calculation, update its ledger entries, then run `scripts/check_claims.py` on that ledger.
   - Then run the configured reviewer, unless the config sets it to `none`. Give it the diff with its enclosing paragraphs, the source pages the edit cites, and the places that refer to the changed text. It widens to the whole section when the edit changes a claim, a number, a derivation, a figure or the teaching order, or when its reach is unclear. It reports a finding only with its quote, the rule it breaks and its evidence, never a matter of taste, as the STRICTNESS line of the review prompt in `references/verification.md` says. A diff review is not cheaper than a whole-guide review, but it finds more.
   - The reviewer writes its findings to the one file its brief allows (for example `WORK/review/edit-N.txt`), and returns only the verdict, the counts and at most three blockers. A brief that says "do not edit any file" with no exception blocks that write, and the full report then comes back into the conversation.
   - Confirm each finding against the text and the source before applying it. Check its suggested replacement text by the same rules: a reviewer's wording can carry a new error.
   - Re-check only the lines the fixes changed: `check_edit.py` again, then the second reviewer from the config if one is set (a different model family), or a fresh pass of the first. Repeat until no finding is confirmed, at most two more rounds. Name any finding still open when you report the edit.
   - A new general-purpose subagent costs 40,000 to 60,000 tokens before it does any work, so use `guide-part-writer` when it is installed. For a follow-up round on the same files, resume the agent that already read them, and make a two-line fix inline.
   - Note the outcome under the log entry.
5. **Distil.** After a guide is delivered, or when the log holds five new entries, group the new entries:
   - `preference` entries become proposed rules in the preferences, each with its source entries. A rule becomes `active` only after the user approves it. A new rule that conflicts with an older one replaces it: mark the old one `retired`, and say which.
   - `quality` entries become proposed edits to the skill itself, in `skill-proposals.md` in the same folder. The skill's own files change only when its maintainer approves.
6. **Retire.** When the user reverses a preference, mark the old rule `retired` with the date. Do not delete it, so that it is not proposed again.

## Privacy

The log and the preferences hold the user's own words and the titles of their sources. Never copy them into the skill's folder, a guide, a commit or a shared file. Send them to a reviewer only when the user asks.
