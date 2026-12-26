from collections.abc import Callable, Iterator
from datetime import date, datetime, time, timedelta
from itertools import groupby

from croniter import croniter

from clock import Clock
from models.subagent import Subagent
from shared_models.subagents import CalendarEntry, ScheduledSubagent, ScheduledSubagents, SubagentCalendar

CALENDAR_DAYS = 7
MAX_SINGLE_RUNS_PER_DAY = 3


class SchedulePlanner:
    def __init__(self, list_subagents: Callable[[], list[Subagent]]) -> None:
        self._list_subagents = list_subagents

    def get_scheduled_subagents(self) -> ScheduledSubagents:
        now = datetime.now(Clock.timezone)
        scheduled = []
        for subagent in self._list_subagents():
            next_run = self._next_run(subagent, now)
            if next_run is None:
                continue
            scheduled.append(
                ScheduledSubagent(
                    agent_id=subagent.agent_id,
                    user_facing_title=subagent.user_facing_title,
                    cron=subagent.cron,
                    next_run=next_run,
                )
            )
        return ScheduledSubagents(now=now, subagents=sorted(scheduled, key=lambda entry: entry.next_run))

    def get_calendar(self, first_day: date) -> SubagentCalendar:
        start = datetime.combine(first_day, time.min, Clock.timezone)
        end = datetime.combine(first_day + timedelta(days=CALENDAR_DAYS), time.min, Clock.timezone)
        entries = [
            entry
            for subagent in self._list_subagents()
            for _, runs in groupby(self._runs_between(subagent, start, end), key=datetime.date)
            for entry in self._entries_of_day(subagent, list(runs))
        ]
        return SubagentCalendar(
            now=datetime.now(Clock.timezone), entries=sorted(entries, key=lambda entry: entry.starts_at)
        )

    def _next_run(self, subagent: Subagent, now: datetime) -> datetime | None:
        cron, target = subagent.cron, subagent.time
        if cron:
            return croniter(cron, now).get_next(datetime)
        if target:
            return Clock.parse(target).astimezone(Clock.timezone)
        return None

    def _runs_between(self, subagent: Subagent, start: datetime, end: datetime) -> Iterator[datetime]:
        cron, target = subagent.cron, subagent.time
        if cron:
            schedule = croniter(cron, start - timedelta(seconds=1))
            while (run := schedule.get_next(datetime)) < end:
                yield run
        elif target:
            run = Clock.parse(target).astimezone(Clock.timezone)
            if start <= run < end:
                yield run

    def _entries_of_day(self, subagent: Subagent, runs: list[datetime]) -> list[CalendarEntry]:
        multiple_runs = len(runs) > MAX_SINGLE_RUNS_PER_DAY
        return [
            CalendarEntry(
                agent_id=subagent.agent_id,
                user_facing_title=subagent.user_facing_title,
                cron=subagent.cron,
                starts_at=run,
                multiple_runs=multiple_runs,
            )
            for run in (runs[:1] if multiple_runs else runs)
        ]
