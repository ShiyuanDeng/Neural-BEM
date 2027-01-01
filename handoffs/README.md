# Handoffs

A handoff note lets a fresh session of the same agent continue without the
old chat. Notes live here, one file per session:

```text
handoffs/
  coordinator/
    2026-11-30T1622Z_fc4694fa-86cc-47ba-86be-116586cfb1a0.md
  investigator-claude/
  investigator-codex/
```

- **Folder:** the agent's Herdr name (`herdr agent get "$HERDR_PANE_ID"`).
  A pane subagent uses the name its parent gave it.
- **File:** `<UTC time the note was created>_<session id>.md`. Take the time
  from `date -u +%Y-%m-%dT%H%MZ`.
- **Session id:** Claude reads `$CLAUDE_CODE_SESSION_ID`. Codex uses the id
  from `/status`, which is also the end of its
  `~/.codex/sessions/<yyyy>/<mm>/<dd>/rollout-*-<id>.jsonl` file name.

Plans, results and discussion stay in `docs/iterations/`. A note links to
them and does not copy them. Older `handoff.md` files under
`docs/iterations/` are history.

## When to hand off

Hand off at a finished step, when one of these holds:

- Context use is over 80%: Codex `/status` shows less than 20% left; for
  Claude, the coordinator checks `/context` or the session file. A
  low-context notice or one summary also counts.
- The next task is unrelated to the current chat.
- The coordinator or the user asks.

The coordinator checks every agent's context, its own included, at each
finished step, and starts the handoff without being asked. It keeps its own
note current after every decision, so it can be restarted at any time.

A new task may get a new investigator: the coordinator can open one itself.

## Steps for the agent handing off

1. Commit and push your finished work, by path.
2. Write the note from the template below. It is done when a fresh session
   could take the next step from the note and its links alone.
3. Commit and push the note, by path.
4. Tell the coordinator, naming yourself first:
   `herdr agent prompt coordinator "<your name>: handoff ready at <path>"`.
5. Wait. The coordinator starts your new session.

## Steps for the coordinator

1. Read the note. Check it against the pane, the process list and
   `git status`: every running process, open pane and open question is in it.
2. Save the old session id. Start the new session in the same pane
   (`/clear` in Claude, `/new` in Codex). If Codex offers a worktree
   choice, select **Use current Git worktree**. Check the fresh prompt,
   model and effort in the visible pane. If the effort reset, use
   `/model` and apply the previous effort to this session only.
3. Prompt the new session with its name, this file and the note's path.
   Codex can keep the old id until the first message. After sending,
   check that the session id changed and the new session acknowledged
   the task. A prompt receipt only confirms that Herdr sent keystrokes.
   If a user draft is visible, leave it untouched and wait.
4. Record the new session id and note path in the coordinator note.

The coordinator hands itself off the same way. Its detached command
must check the visible pane and verify pickup too. If a wait expires
with the old id, inspect the pane for a pending choice or a prompt
already in progress before retrying. Never send the assignment based
on the old session being idle alone.

## Steps for the new session

1. Read this file, the note, and the files the note lists first.
2. Check what the note says is running before you launch anything.
3. Create your own note file now, with a "Continues from" link to the old
   one, and reply to the coordinator with its path.

## Template

```markdown
# <agent name>: <one-line task>

- Session: <session id> · pane <id> · model and effort
- Written: <UTC time> · Continues from: <previous note or "first session">
- Reports to: <coordinator or parent agent>

## Task
The user's question in their words, with the limits they set.

## Done
Each finished step with a link to its file or commit.

## In progress
What is half done, and where it stands.

## Running now
Each process: PID, start time, state file, stop file. Write "already
running, do not relaunch". List the watchers a new session must start again.

## Panes and subagents
Name, pane id, task, state.

## Decisions
Each decision, who made it, and the user's words where they gave any.

## Open questions
Who must answer each one.

## Next step
The first action for the new session.

## Read first
Links, in reading order.
```
