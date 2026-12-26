const WEEKDAYS = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"];
const MONTHS = ["", "jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"];
const PART = /^(\*|\w+)(?:-(\w+))?(?:\/(\d+))?$/;
const MAX_HOUR_STEP = 6;

function toNumber(text, names) {
  const index = names.indexOf(text.toLowerCase());
  return index >= 0 ? index : Number(text);
}

function parseField(field, min, max, names = []) {
  const values = new Set();
  for (const part of field.split(",")) {
    const match = PART.exec(part);
    if (!match) return null;

    const [, start, end, step = "1"] = match;
    const from = start === "*" ? min : toNumber(start, names);
    const openEnd = start === "*" || match[3] ? max : from;
    const to = end ? toNumber(end, names) : openEnd;
    const valid = Number.isInteger(from) && Number.isInteger(to) && min <= from && from <= to && to <= max;
    if (!valid || Number(step) === 0) return null;

    for (let value = from; value <= to; value += Number(step)) values.add(value);
  }
  return [...values].sort((a, b) => a - b);
}

function evenStep(values, total) {
  const step = total / values.length;
  return values.every((value, index) => index === 0 || value - values[index - 1] === step) ? step : null;
}

function describeTimes(minutes, hours) {
  if (minutes.length === 1 && hours.length === 1) return { kind: "once" };
  if (hours.length === 24) {
    if (minutes.length === 1) return { kind: "hours", step: 1 };
    const step = evenStep(minutes, 60);
    if (step) return { kind: "minutes", step };
  }
  if (minutes.length === 1) {
    const step = evenStep(hours, 24);
    if (step && step <= MAX_HOUR_STEP) return { kind: "hours", step };
  }
  return { kind: "several" };
}

function describeDays(monthDays, months, weekdays) {
  const everyMonthDay = monthDays.length === 31;
  const everyMonth = months.length === 12;
  const everyWeekday = weekdays.length === 7;

  if (everyMonthDay && everyMonth) return everyWeekday ? { kind: "daily" } : { kind: "weekdays", weekdays };
  if (!everyWeekday || monthDays.length !== 1) return null;
  if (everyMonth) return { kind: "monthly", day: monthDays[0] };
  return months.length === 1 ? { kind: "yearly", month: months[0], day: monthDays[0] } : null;
}

export function describeCron(cron) {
  const [minute, hour, monthDay, month, weekday] = cron.trim().split(/\s+/);
  const minutes = parseField(minute, 0, 59);
  const hours = parseField(hour, 0, 23);
  const monthDays = parseField(monthDay, 1, 31);
  const months = parseField(month, 1, 12, MONTHS);
  const weekdays = parseField(weekday, 0, 7, WEEKDAYS);
  if (!minutes || !hours || !monthDays || !months || !weekdays) return null;

  const mondayFirst = [...new Set(weekdays.map((day) => day % 7 || 7))].sort((a, b) => a - b);
  const days = describeDays(monthDays, months, mondayFirst);
  return days && { days, times: describeTimes(minutes, hours) };
}
