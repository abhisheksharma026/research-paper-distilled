# The rule core

Read this first, in every part writer, editor, reviewer and fixer. It holds the rules that every piece of guide text must meet, in short form. The full rules, with their examples, are in `references/writing.md`, `references/voice.md` and `references/layout.md`. When one of these rules changes there, change its line here in the same edit.

- **Source fidelity.** Compute every number with code before writing it. Each claim is exactly as strong as its source or derivation, with its conditions stated (an unrestricted model, positive densities, which player moves last). Quotes stay verbatim.
- **Story flow.** Point back, never forward: no link and no words such as "below", "the next sections", "before we build" or "section 9 shows". Put each prerequisite before its first use.
- **Why lines.** Every section and subsection opens with one italic sentence that says why the reader needs it now. Write the reason directly, with no label such as "Why this step:". It is a claim like any other: no overstatement.
- **The running example** travels across the parts, and each worked number shows its one-line sum.
- **Plain technical English.** One idea per sentence. At most 25 words per sentence; a formula counts as one word. Common words, active voice, no idioms or metaphors, one name for one thing, no emojis.
- **No source in the teaching text:** no author names, "the paper" or equation numbers. Dates and conditions stay.
- **Logical questions.** Each answer stands alone: the result, the step that produces it, what it means and its conditions, with no section numbers.
- **Scope.** Change only what the task names.
- **Check before handing back.** For an edit, `scripts/check_edit.py BEFORE AFTER LEDGER` prints no failures.
