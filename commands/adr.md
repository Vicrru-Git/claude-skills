---
description: Record one decision settled in this session as a numbered decision record (ADR) in the project's records folder. The record holds the rules the decision sets, the reason for each and the alternatives rejected, so a later session neither undoes it nor proposes the rejected option again. Asks where records go when the project does not say. Commits nothing.
argument-hint: "[the decision to record]"
disable-model-invocation: true
---

Record one decision from this session as a decision record. A record has one job. A later session starts cold: without the record it changes deliberate code back to the obvious form, or proposes again the option that was rejected. So a record holds rules that a change can be checked against, each with the reason that makes it hold, and nothing else. You write the record and, where it applies, one comment in the code. You commit nothing.

The text typed after `/adr`, when there is any: `$ARGUMENTS`

## 1. Pick the decision

- The typed text names the decision.
- With no typed text, it is the decision this conversation settled. When it settled several, ask which to record, more than one allowed, and write one record for each.
- When the typed text is empty and the conversation settled nothing, say so in one line and stop.

## 2. Check that it deserves a record

All three must hold. When one fails, say which in one sentence and write nothing:

- **Costly to reverse.** Changing course later costs real work or real risk.
- **Surprising without context.** A session that reads only the code would ask "why this way?", or would "fix" it.
- **A real trade-off.** There was another reasonable option, and this one was chosen for a reason you can state.

Strong candidates: a deliberate departure from the obvious way, a constraint the code does not show (the platform, a legal rule, a budget), an explicit "we do not use X", a boundary between modules, a choice that ties the project to a vendor. Weak ones: anything one file shows by itself, a naming convention, a decision the next session would reach the same way.

Then try a comment first. A decision that lives at one place in the code belongs in a comment at that place, where a session reads it exactly when it reads the code. Write the comment, say so in one line, and stop. A record is for a decision that spans several files, or that has no single place in the code.

## 3. Find where records live

- The folder that `CLAUDE.md` names for decision records.
- Otherwise the first of `docs/adr/`, `docs/decisions/`, `doc/adr/` and `adr/` that exists.
- Otherwise write nothing yet: ask the person where records go, with `docs/adr/` as the recommended answer.

**The form is the person's choice too.** When the folder already holds records in another form (Status, Context, Decision, Consequences, for example), write nothing yet: ask whether the new record takes the form below or the folder's own, and wait for the answer. Never pick for them, since a team's records are in their form on purpose. In the folder's own form, still state each rule, its reason and the alternatives rejected.

**The line in `CLAUDE.md`.** A later session finds the records only when `CLAUDE.md` sends it to them. When the root `CLAUDE.md` has no line that tells a session to read the matching records before it changes a file, offer this one: "Decision records live in `<folder>`. Before you change a file, read the records whose `paths:` match it." Offer it in the same question when you are already asking for the folder or the form; otherwise write the record first and offer the line in your reply. Add it only on a yes.

## 4. The form

```markdown
---
paths: [src/db/**, scripts/migrate.sh]
replaces: [3, 4]
---
# <Title>

<Premise: what every rule below shares, in one or two sentences.>

- Must: <one rule>
  Why: <a fact, a mechanism or an incident>
  Tempting: <the obvious move against this rule, and why it fails>
  Guard: `<a command that only reads>` <what it prints while the rule holds>
  Reopen if: <the condition under which the rule stops being true>
- Rejected: <an alternative for the whole decision>. <Why it fails.>
```

- `paths:` lists the files the rules govern, as globs relative to the repository root, with forward slashes: a later session reads this record before it changes a file they match. List a file only when a rule names it or binds it. `paths: []` is for a decision with no place in the code. Keep it rare, since every session then has to read the record.
- `replaces:` appears only when this record absorbs earlier ones, and holds their numbers.
- A `Must` is one rule on one line, worded so that a change either keeps it or breaks it.
- Every `Must` has a `Why`, and a `Why` is a fact, a mechanism or an incident ("the provider cuts off above 10 requests a second", "two customers were charged twice in March 2031"), never a value word such as "simpler" or "cleaner". A later session weighs the rule against the obvious form: a value loses that contest and a fact wins it.
- A `Why` that rests on a number names the date of the number, and its rule takes a `Reopen if` with the number that would change it.
- `Tempting`, `Guard` and `Reopen if` appear only when they have real content.
- A `Guard` is a command that only reads (a search, one test) with what it prints while the rule holds. Run it once and keep it only when it passes now.
- One `Rejected` item per alternative that was weighed. Its first sentence names the alternative; the next says why it fails.
- Keep it short: a premise of about 30 words, a rule with its fields of about 60, and at most 8 rules. More than 8 is two decisions: split them by the files they govern.
- No heading but the title, and no status, date or author: git holds the history. Never mark a record deprecated or superseded. When a decision changes, rewrite its record in place, or fold it into the record that replaces it and list its number under `replaces:`.
- Write the record in the language of the folder's records; with none, in the language of `CLAUDE.md`. The labels (`Must`, `Why`, `Tempting`, `Guard`, `Reopen if`, `Rejected`) stay in English.

## 5. Write

1. The root is what `git rev-parse --show-toplevel` prints; outside a git repository, the working directory. Read the title and the `paths:` of every record in the folder. When one already covers this subject, rewrite its items in place to the new truth and keep its number and its file name: one subject, one record.
2. Otherwise the record is a new file. Its number is one above the highest number a file in the folder holds now or ever held, so a removed record's number never names a second decision: `git log --diff-filter=A --name-only --format= -- <folder>` lists the files history held. Follow the number width and the name pattern of the folder's records; with none, `NNNN-<slug>.md`, four digits, the slug at most five key words of the title in lower case with hyphens.
3. Write the items from the decision: one `Must` per rule it sets, the `Why` behind each, the `Tempting` move it forbids, a `Guard` where a read-only check exists, a `Reopen if` where an assumption could change, and one `Rejected` item per alternative weighed. The code holds the how; the record holds the rules and their reasons.
4. Check the record. Each glob of `paths:` matches at least one tracked file: `git ls-files -- ':(glob)<glob>'` prints something. A glob that prints nothing is wrong: fix it. Each `Guard` passes when you run it.
5. Where a rule lives at a place in the code that this session touched, add a one-line comment there that cites the record, as `ADR NNNN` or in the form the code already uses for such citations.
6. Reply in the language the person writes in: the record's path, how many rules it holds, each comment you added as `path:line`, the line added to `CLAUDE.md` or the offer to add it, and that nothing is committed.
