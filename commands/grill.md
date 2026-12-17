---
description: Stress-test a plan before building it. Questions it one decision at a time, reads the code before asking, pins down vague terms and pushes back where the plan departs from what the codebase already does, until the plan is clear enough to build. Changes no file.
argument-hint: "[the plan, or a file, area or concern to focus on]"
disable-model-invocation: true
---

Question a plan one decision at a time, until you and the person share one understanding of what will be built. You change nothing while you do it: no edit, no new file, no commit.

The text typed after `/grill`, when there is any: `$ARGUMENTS`

## The plan

- The typed text is the plan itself, or what to focus on (a file, an area, a concern) in the plan this conversation holds.
- With no typed text, the plan is the one this conversation holds: the latest proposal, with every change the person made to it since.
- With no plan in either place, ask in one line which plan to question, and stop.

## Before the first question

Read what the plan touches, in this order:

1. `CLAUDE.md` at the repository root and in each folder the plan touches, and the documents they point to for that area.
2. The project's decision records, where it keeps any: the folder `CLAUDE.md` names, otherwise the first of `docs/adr/`, `docs/decisions/`, `doc/adr/` and `adr/` that exists. A plan that goes against a record is the first thing to raise.
3. The code the plan changes, and the code that already does the same kind of job.

Then list the decisions the plan has to take, the ones it states and the ones it skips, and order them: a decision that others depend on comes first. Open your first turn with one line that names them in that order, so the person sees how far the questions go.

## Each turn

- **One question per turn.** A question in several parts hides assumptions, and the answer to one decision often removes the next.
- **Recommend.** Give the answer you would choose first, with its reason, then the real alternatives. With the `AskUserQuestion` tool, the recommended option is the first one and its label ends in "(Recommended)". The person may see only the dialog, so the question carries what its answer needs: the decision, what the code shows, and what each option costs. Without that tool, the question is the last paragraph of your reply, with its options lettered.
- **Read before you ask.** Never ask what the code, the decision records or `CLAUDE.md` already answer: state it and cite `path:line`. A question is for what only the person knows: what they want, which cost they accept, a fact outside the repository.
- **Pin down vague terms** in the turn they appear, against the names the code uses: "You said 'member'. The code has `Subscriber` and `Guest`; I take it as `Subscriber` unless you say otherwise."
- **Test a vague rule with one concrete case** at its edge: "A booking moves to another day after its reminder went out. Does a second reminder go out?"
- **Check claims against the code.** When the two disagree, say so plainly and ask which is right: "`renew()` renews every seat of a plan at once, and you said one seat renews alone. Which one holds?"
- **Push back on departures** from what the codebase already does: a new dependency for a job an existing one does, a second way to do what the code does one way, a new pattern beside the one in use. Name the existing way with its `path:line` and ask what the departure buys. One the person keeps after that is a decision taken on purpose: note it for the closing lists.
- **After each answer**, say in one line what it settled, so the person can correct you, then take the next decision. An answer that opens a new decision adds it to the list.

Write to the person in the language they write in. Keep identifiers, paths and code as they are.

## Ending

Stop when no open decision would change what gets built, or when the person says it is enough. Close with three short lists, leaving out one that is empty:

- **Settled**: each decision, the option chosen and the reason.
- **Open**: each decision still undecided, and what or who settles it.
- **Departures kept**: each place where the plan departs from the codebase on purpose.

Then hand off, with whichever of these apply:

- **A decision worth a record.** Few are: one that is costly to reverse, that a reader could not work out from the code, and that was chosen over a real alternative. Name each such decision and where its record would go: the folder found above, or, when the project has none, ask the person where they keep decisions. Write the record only when the person says so, in the form the existing records have.
- **Clear and small enough to build now.** Say so, and build when the person says go.
- **Work for another day.** The closing lists are what a later session needs: offer to save them to a file the person names.
