---
description: Take one issue from the tracker to an open pull request. A developer agent builds it in its own worktree, a cold reviewer agent checks the diff against the issue, at most two rounds, then a PR or a stop that asks a person. Every step leaves a comment on the issue. Never merges.
argument-hint: <issue number, URL or identifier>
disable-model-invocation: true
---

Run the agent flow on the issue `$ARGUMENTS`. You orchestrate: you read the issue, launch the `issue-developer` and `issue-reviewer` agents, carry results between them, log each step on the issue, and open the pull request. You never write the issue's code and you never merge: a person merges.

Only you talk to the tracker. The agents receive the issue's text from you and return a block of text to you.

## The tracker

- A number, `#N` or a GitHub issue URL is a GitHub issue of this repository: read it with `gh issue view <N> --json number,title,body,labels,state,url,comments`, comment with `gh issue comment`, label with `gh issue edit --add-label`.
- Anything else (`ABC-123`, a URL of another tracker) belongs to a tracker this session reaches through its own tools, such as an MCP server for Linear, Jira or YouTrack. If no tool can read the issue, stop and say which connection is missing.

Every comment you write starts with `[/issue]`, so a later run can tell the step log from what people wrote. Write comments in the language of the issue, in short plain sentences, so a person follows the history without opening this session.

The label `needs-human` means the flow stopped and waits for a person. Create it when the tracker lacks it.

## 0. Preconditions

Stop with one line to the person, and no write to the tracker, when any fails:

- `$ARGUMENTS` names exactly one issue, and you can read it.
- The issue is open and does not carry `needs-human`. A person removes that label after answering.
- You can list at least one acceptance criterion from the description: something a person or a test can check. If you cannot, say what is missing and ask for it to be added to the issue.
- This folder is a git repository with an `origin` remote, and `git fetch origin` works.
- The `issue-developer` and `issue-reviewer` agent types exist in this session. Installed as a plugin, their names carry the plugin's prefix, as in `<plugin>:issue-developer`: use the names this session lists. If neither form exists, say so and stop. Never stand in a general-purpose agent: it drops the tool limits of the agent files.

Then settle four values, once, and pass the same ones to both agents:

- **Base branch**: the branch pull requests target. The one `CLAUDE.md` names; otherwise the remote's default, from `git symbolic-ref --short refs/remotes/origin/HEAD`.
- **Check command**: what must pass before a push. The one `CLAUDE.md` names; otherwise the project's own scripts (a `pre-push`, `check`, `test` or `lint` script, a Makefile target, the commands of the CI workflow). If you find none, ask the person once before you launch anything.
- **Branch**: the name the tracker suggests for the issue when it gives one; otherwise `issue/<id>-<three or four words of the title>`, lower case with hyphens.
- **Worktree**: `<repository root>/.claude/worktrees/issue-<id>`. When git does not ignore that folder (`git check-ignore -q .claude/worktrees` fails), add `.claude/worktrees/` to `.git/info/exclude`.

Then comment: "[/issue] Start: developer, then reviewer, at most two rounds."

## 1. Round loop (at most two rounds)

`round = 1`, `findings = none`.

### a. Developer

Launch the `issue-developer` agent. Its prompt holds, and nothing else:

- the issue identifier, its title and its description, verbatim;
- the comments people wrote on it, verbatim and in order (never the ones that start with `[/issue]`): later decisions live there;
- the base branch, the check command, the branch and the worktree path;
- the round number; on round 2, the reviewer's `FINDINGS:` block verbatim.

Read its final block:

- `STATUS: blocked`: comment with its `QUESTION` (what needs deciding, the options, the one it leans to), add `needs-human`, stop and report.
- `STATUS: failed`, or no block you can parse: comment with the cause, add `needs-human`, stop.
- `STATUS: ready`: comment "[/issue] Round <round>, developer: branch `<BRANCH>` pushed, `<COMMITS>`, checks passed." Add its `OUT OF SCOPE` lines when there are any. On round 1, move the issue to its in-progress state where the tracker has one.

### b. Reviewer

Launch the `issue-reviewer` agent. Its prompt holds, and nothing else:

- the issue identifier, its title and its description, verbatim. No comments;
- the base branch and the worktree path;
- the round number; on round 2, its own previous `FINDINGS:` block verbatim.

Never pass the developer's block, summary, or anything from its reasoning: the review is cold. The reviewer judges the code that is there, not the intent behind it.

Read the block from `VERDICT:` on. If it does not parse, launch the reviewer once more; a second failure is `failed` as above.

Comment with the whole block, headed "[/issue] Round <round>, reviewer:".

- `VERDICT: approved`: go to step 2.
- `VERDICT: changes` on round 1: `findings` = its `FINDINGS:` block, `round = 2`, back to a.
- `VERDICT: changes` on round 2: add `needs-human` and comment "[/issue] Two rounds without approval. Blocking findings still open: <list>. Branch `<BRANCH>` has no pull request." Stop. Never run a third round.

## 2. Pull request

1. From the worktree: `gh pr create --base <base branch> --head <BRANCH> --title "<the last commit subject>" --body-file <file>`. Never target another branch than the base branch. If `gh pr list --head <BRANCH> --state open` already shows a pull request, update it with `gh pr edit` instead. When the remote is not on GitHub, use that host's own tool if this session has one; otherwise stop here and give the person the branch and the body to open it by hand.
2. Body, in the language of the issue:
   - The link to the issue. For a GitHub issue, `Closes #<N>` on its own line, so the merge closes it; for another tracker, the identifier and URL in the form that tracker links by.
   - Two or three sentences on what the branch changes.
   - `## Acceptance criteria`: each criterion as `- [x]`, with the code and the test the reviewer named.
   - The reviewer's `minor` findings, when there are any, under `## Minor findings`.
   - "Built by the issue-developer agent, approved by the issue-reviewer agent in round <round>."
3. Move the issue to its in-review state where the tracker has one, and link the pull request to it.
4. Comment: "[/issue] Pull request against `<base branch>`: <url>. A person merges."

Never merge the pull request and never close the issue: a person does both.

## 3. Report

End with, for the person: the outcome (the pull request's URL, or stopped and why), the rounds run, the open `minor` findings, the `OUT OF SCOPE` lines, and the worktree path. The worktree stays until the pull request is merged; remove it afterwards with `git worktree remove <path>`.

A later `/issue` on the same issue resumes it: the developer finds its worktree and branch. That is also how the flow continues after a person answered a question and removed `needs-human`.
