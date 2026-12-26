const MS_PER_DAY = 86_400_000;
const DAYS_PER_WEEK = 7;

const toDay = (milliseconds) => new Date(milliseconds).toISOString().slice(0, 10);

export const dayOf = (timestamp) => timestamp.slice(0, 10);

export function deviceDay() {
  const now = new Date();
  return toDay(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()));
}

export const addDays = (day, count) => toDay(Date.parse(day) + count * MS_PER_DAY);

export const daysBetween = (from, to) => (Date.parse(to) - Date.parse(from)) / MS_PER_DAY;

export function startOfWeek(day) {
  const daysSinceMonday = (new Date(day).getUTCDay() + 6) % DAYS_PER_WEEK;
  return addDays(day, -daysSinceMonday);
}

export const weekFrom = (firstDay) => Array.from({ length: DAYS_PER_WEEK }, (_, index) => addDays(firstDay, index));

const formatter = (locale, options) => new Intl.DateTimeFormat(locale, { ...options, timeZone: "UTC" });

export const formatDay = (day, locale, options) => formatter(locale, options).format(Date.parse(day));

export const formatDayRange = (from, to, locale, options) =>
  formatter(locale, options).formatRange(Date.parse(from), Date.parse(to));
