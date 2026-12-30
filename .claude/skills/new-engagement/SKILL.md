---
name: new-engagement
description: Start an FDE engagement with a team. Use when Nick names a new team to work with, or wants to start the next item in portfolio/queue.md.
argument-hint: <team name> [short name]
---
Start an engagement for: $ARGUMENTS

1. Run `python fde.py new-engagement "<team>" --name <short-name>`. Leave out `--name` if Nick gave none. Use `new-engagement --after` for a new candidate. If the queue row says `start`, wait for the explicit decision described in the advance skill.
2. Ask Nick for a human-reviewed `0-intake/extract.md` using `stages/0-intake/templates/extract.md`. Never write or certify this file, save a transcript or ask for raw notes.
3. Continue with `/advance <name>` once reviewed input or an assigned ticket is available. A focus file alone is insufficient.
