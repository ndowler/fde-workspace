---
name: new-engagement
description: Start an FDE engagement with a team. Use when Nick names a new team to work with, or wants to start the next item in portfolio/queue.md.
argument-hint: <team name> [short name]
---
Start an engagement for: $ARGUMENTS

1. Run `python fde.py new-engagement "<team>" --name <short-name>`. Leave out `--name` if Nick gave none. For an item already in `portfolio/queue.md`, run the command shown in its row.
2. If Nick gave notes or a transcript in this chat, save them word for word as `engagements/<name>/0-intake/notes.md`, minus anything that identifies an employee who is the subject of HR work. Then continue with `/advance <name>`.
3. Otherwise tell him which folder to drop notes into, and that `/advance <name>` takes it from there.
