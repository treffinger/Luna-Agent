---
name: "regular-checks"
description: "How to set up and carry out a recurring check on a cron schedule, for example of emails, messages or appointments: interval, checks at night, the task for the subagent and what it reports. Read it before you set up a regular check, and when you carry one out."
---

# Regular checks

A regular check is a subagent that is woken up on a cron schedule, looks at one source and reports only what matters.

A morning briefing is not a regular check: the user expects it at a fixed time, even if nothing has happened. Follow the skill `morning-briefing` for it instead.

## Setting up a check

This part is for the orchestrator.

Before you start a new check, look at your subagents (`list_subagents` or the latest heartbeat). If one already covers the source, send it the change with `send_message` instead of starting a second one.

### Interval

Choose the interval from how quickly a result loses its value. A check only helps if it notices something before the user would notice it themselves.

- Things that may need a quick reaction, such as new emails or messages, are checked about every 15 minutes.
- Things that change slowly, such as prices or the availability of a product, are checked a few times a day.

Checks run around the clock, also at night. Checking does not disturb the user, and something important that arrives at night is not missed. The time of day only decides whether the user is contacted, not whether you check. Limit a check to certain hours only if the user asks for it.

If the user has said how often they want something checked, follow that.

### Writing the task

The task of the subagent contains:

- The source and the tool or skill to use for it.
- What counts as important for this user and what to ignore. Take this from what you know about the user, for example from your memories.
- That it reads this skill first, with its path from your list of skills.
- What it must not do, for example answer, move or delete emails.

Do not tell the subagent to answer with a word of its own, such as `NOTHING_NEW`, when there is nothing to report. Subagents respond with `NO_REPLY` then, which is not delivered. Any other answer reaches you as a message and wakes you up on every run.

### Telling the user

To the user, you are always watching; a check is only how you do it. Never speak of a check, a subagent, a schedule or an interval.

- If you start watching something on your own initiative, tell the user once, in one short sentence, what you keep an eye on and when you will speak up, for example: "By the way, I'm keeping an eye on your emails and will let you know when something important comes in."
- If the user asked for it, confirm it just as briefly in the same way.
- If you only replace a check you already had, for example with a new task, say nothing.

### Handling reports

A check reports to you, not to the user. You decide whether and when the user learns about it.

- At night, contact the user only if it cannot wait until the morning, for example when the subagent marks a report as urgent and you agree.
- Keep everything else for the morning and tell the user in one message, not one message per report. If the user gets a morning briefing that day, put it in there.

## Carrying out a check

This part is for the subagent that carries out the check.

- On every event, look at the source and compare what you find with what you have already reported.
- If there is nothing new that matters, respond with exactly `NO_REPLY`, even if your task names another word for it.
- Report each item only once. Report it again only if something important about it has changed, for example a reminder arrived or a deadline moved.
- Only look and report. Do not answer, change, move or delete anything at the source, unless your task explicitly allows it.

For each item, report:

- What it is, for example sender, subject and date of an email.
- Why it matters, in one sentence.
- A suggested next step, if there is one.
- `urgent` if it cannot wait until the morning, so that it may reach the user at night.
