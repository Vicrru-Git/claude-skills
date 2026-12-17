---
description: Tidy the project's decision records (ADRs). Finds records that overlap, that the code contradicts, that govern files which no longer exist, that grew too long, or that are cited but missing; shows the plan and, on a yes, merges, rewrites or removes them and fixes every citation. Commits nothing.
argument-hint: "[the records folder, when the project has more than one]"
disable-model-invocation: true
---

Keep the project's decision records a small set of rules that are still true. You read every record, show the person what you would change and why, and apply only what they approve. When in doubt, the record stands. You commit nothing: the person reviews the changes with `git status` and `git diff`.

The text typed after `/adr-fold`, when there is any: `$ARGUMENTS`

## The form a record should have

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

`paths:` holds globs relative to the repository root for the files the rules govern, and `paths: []` marks a decision with no place in the code. `replaces:` holds the numbers of the records folded into this one. Every `Must` has a `Why` that is a fact, a mechanism or an incident; the other fields appear only with real content. A record holds at most 8 rules, each with its fields in about 60 words, and no status, date or author.

## 1. Read

1. The folder is the typed one; otherwise the one `CLAUDE.md` names for decision records; otherwise the first of `docs/adr/`, `docs/decisions/`, `doc/adr/` and `adr/` that exists. With no folder, or an empty one, say so in one line and stop.
2. Read every record whole, in one round of parallel reads.
3. Collect the citations: `git grep -nE "ADR[ -]?[0-9]+"` over the repository, and a search for the folder's path. Keep each hit as number, file and line.
4. For each record in the form above, check its globs: `git ls-files -- ':(glob)<glob>'` prints the tracked files a glob matches.
5. Read each `Guard` before you run it. Run it only when it only reads: a search, a listing, one test. A command that writes, deletes, installs or reaches the network is never run: list it in the plan as "not run".

## 2. Find what is wrong

- **Another form.** A record without the frontmatter and the items above. Its rules do not reach a later session by its `paths:`. Action: convert it. The records may be a team's own writing, so name each one in the plan and convert only those the person approves.
- **Cluster.** Three or more records about one subject. Action: merge them into one. Records that govern the same files are not a cluster by that alone: judge the subject.
- **Mirror.** A record that restates another for a second place in the code. Action: merge it into the original.
- **Drift.** A `Guard` that fails, or code that contradicts a `Must`. Confirm it by reading the code or by running the check, never from memory. When the code is the deliberate side, the action is to rewrite the rule. When the code looks like the mistake, the plan asks the person which side is wrong.
- **Dead.** A glob that matches no file. Action: point it at where the files went, or drop it. When every glob of a record is dead, its subject is gone: propose to remove the record, since git history keeps it.
- **Oversized.** More than 8 rules, or rules far past their size. Action: split the record by the files its rules govern, or trim the items.
- **Stale reason.** A `Reopen if` that has come true, or a number in a `Why` that the repository now contradicts. Check each against the repository as it stands. A number the repository can neither confirm nor contradict is not stale: the record stands. Action: measure again and rewrite the reason with its date, reopen the rule, or propose to drop a rule that nothing supports any longer.
- **Dangling citation.** A citation of a number that no file holds. Action: point it at the record whose `replaces:` lists that number, or drop it.

Two records that name each other as halves of one design are a deliberate split: leave them. With nothing wrong, say that the records are healthy in one line and stop.

## 3. Show the plan and ask

Write the plan in the language the person writes in, one line per finding: the record, what is wrong, the evidence as `path:line` or as the command and what it printed, and the action. Then ask one question: apply everything (the recommended answer when no finding is in doubt), apply some of it (the person names which), or apply nothing. A drift where the code may be the mistake is a question of its own. With the `AskUserQuestion` tool, each question carries its own evidence, since the person may see only the dialog. Without that tool, the question is the last paragraph of your reply, with its options lettered. Change nothing before the answer.

## 4. Apply what was approved

- **Convert.** Each decision the record states becomes a `Must` with its `Why`: keep an incident in a clause and drop the how, which the code holds. An option it rejected becomes a `Rejected` item, or the `Tempting` field of the rule it goes against. `paths:` comes from the files the record names and the files that cite it. A `Guard` comes from a test or check the record names: run it once and keep it only when it passes. The number and the file name stay, so every citation stays valid.
- **Merge.** When an existing record already covers the merged subject, rewrite that one in place as the survivor, so its citations stay valid. Otherwise the survivor is a new file, at one above the highest number a file in the folder holds now or ever held: `git log --diff-filter=A --name-only --format= -- <folder>` lists the files history held, and a number is never used twice. The survivor holds the rules of all the folded records inside the size limits, and its `replaces:` gains their numbers. Remove the folded files with `git rm`.
- **Rewrite, trim or split.** Edit in place. The number stays, so no citation changes. A split puts the rules that move in a new record at the next number.
- **Drift where the code is the mistake.** The record stands and you change no code: name the code to fix in the report, as `path:line`.
- **Sweep.** After a merge, a split or a removal, search every affected number again with `git grep -n` and rewrite each citation to the record that now holds its rule. A sentence that tells history keeps the old number, with "(folded into NNNN)" after it.
- **Check again.** Every glob matches a file, every kept `Guard` passes, and no citation dangles.

Write records in the language they were in. The labels (`Must`, `Why`, `Tempting`, `Guard`, `Reopen if`, `Rejected`) stay in English.

## 5. Report

Reply in the language the person writes in: for each finding, the action taken and one line of why; each file written, rewritten or removed, with its number of rules; how many citations changed, by file; each finding left alone and why; and that nothing is committed.
