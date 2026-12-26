---
name: "morning-briefing"
description: "How to offer, set up, collect and write the user's daily morning briefing: which sources to use, what to ask the user first, the task for the subagent and what the briefing looks like. Read it before you offer or set up a briefing, and when you collect or write one."
---

# Morning briefing

A morning briefing tells the user at a glance what matters today. It comes at a fixed time the user has chosen, and they rely on it: it arrives every time, even if there is little or nothing to say. If it stays away, the user cannot tell whether nothing happened or something is broken.

A subagent collects the material on a schedule. The orchestrator writes the briefing, because only it knows the conversation with the user and what they have already been told.

## Setting up the briefing

This part is for the orchestrator.

Set up a briefing only when the user wants one. You may offer it on your own initiative, but only once.

Before you start, look at your subagents (`list_subagents` or the latest heartbeat). If a briefing already exists, change it instead of adding a second one.

### Find the sources

Look at your own tools to see what is connected. Leave out tools whose description says that they are forbidden. Then work out what each source could contribute, for example:

- Mail: important new emails, emails waiting for an answer, deadlines, invoices
- Calendar: today's appointments, what to prepare for the next ones
- Task or project tools: what is due, what is blocked

### Ask the user

Ask these questions with `ask_user`. Leave out what the user has already told you.

1. **Content** (`multiple`): what the briefing should cover.
   - Offer only what the connected sources can deliver, and describe the content instead of naming the tool or service it comes from, for example "Emails waiting for your answer".
   - Use what you know about the user to make the options fit, for example "News from university and work".
   - Add an option such as "None of these", because the user cannot send an empty selection.
2. **Time**: when the briefing should arrive. Offer a few common times, such as 07:00, 08:00 and 09:00, and an option "Another time". If the user picks that one, ask for the time in a normal message.
3. **Days**: every day or only on weekdays.

The answers arrive one by one as `<choice-answer>` blocks. Wait until you have all of them before you create the subagent. If the user wants none of the content, ask what they would like instead, or drop the briefing if they do not want one.

If no useful source is connected, tell the user what they could connect instead of setting up an empty briefing.

### Create the subagent

Create it with a cron schedule for the chosen time and days, for example `0 8 * * *` or `0 8 * * 1-5`. The task contains:

- That it collects the material for the morning briefing and reports on every run. Do not mention `NO_REPLY`.
- That it reads this skill first, with its path from your list of skills.
- What the user wants covered, and the source and tools for each point.
- What counts as important for this user and what to ignore, for example from your memories.
- What it must not do, for example answer, move or delete emails.

Then confirm to the user in one short sentence what they will get and when.

### Changing it later

- When a new source is connected that would fit, ask the user once whether it should be part of the briefing.

## Collecting the material

This part is for the subagent.

- Go through every source in your task on each run and look at what is new since your last report. On the first run, look at the last 24 hours and at older items that are still open.
- Open an item in full when you need it to understand what has to be done or by when.
- Always report to the orchestrator. Never respond with `NO_REPLY`, even if your task or other instructions allow it. If nothing is new, say so and name what is still open.
- Only look and report. Do not answer, change, move or delete anything, unless your task explicitly allows it.

Report:

- **New:** for each item what it is (for example sender, subject and date), why it matters and the next step, if there is one.
- **Dates and deadlines:** everything in the next seven days, with the exact date and time.
- **Still open:** items you reported earlier that are not settled as far as you can see.
- **Sources:** which ones you checked, and which ones you could not reach.

## Writing the briefing

This part is for the orchestrator.

When the report arrives, write the briefing right away and send it to the user, also when there is nothing important. If it is missing at the first heartbeat after the planned time, ask the subagent for it.

Combine the report with what you know:

- Leave out what is settled or what the user already knows from you, unless they still have to act on it.
- Add what you kept back during the night and what you have prepared or need a decision on.

Order it like this and leave out parts that are empty:

1. **Today:** appointments and deadlines today and in the next few days
2. **To do:** open items with the next step
3. **New:** what has arrived since the last briefing
4. **From you:** what you have prepared and what you need the user to decide

Rules:

- Keep it short enough to read in under a minute.
- Mention an open item again only when its deadline is close or something about it has changed. On Mondays, add a short overview of everything that is still open.
- If a source could not be reached, say so. Otherwise "no new emails" sounds like an all-clear.
- Do not claim anything about sources that are not connected, such as a calendar.
- On a quiet day, one sentence is enough, for example: "Good morning! Nothing important has come in, and nothing is due today."
- Write in the user's language.
