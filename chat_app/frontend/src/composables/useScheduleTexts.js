import { useI18n } from "vue-i18n";

import { addDays, dayOf, daysBetween, formatDay } from "../lib/calendar.js";
import { describeCron } from "../lib/cron.js";

const ANY_SUNDAY = "2024-01-07";
const MIN_WEEKDAY_RANGE = 3;

export function useScheduleTexts() {
  const { t, locale } = useI18n();

  const capitalize = (text) => text.charAt(0).toLocaleUpperCase(locale.value) + text.slice(1);
  const weekdayName = (weekday) => formatDay(addDays(ANY_SUNDAY, weekday), locale.value, { weekday: "long" });

  function weekdaysText(weekdays) {
    const first = weekdays[0];
    const last = weekdays.at(-1);
    if (weekdays.length === 1) return t("activities.rhythm.weekday", { day: weekdayName(first) });
    if (weekdays.length >= MIN_WEEKDAY_RANGE && last - first === weekdays.length - 1) {
      return t("activities.rhythm.weekdayRange", { from: weekdayName(first), to: weekdayName(last) });
    }
    return new Intl.ListFormat(locale.value).format(weekdays.map(weekdayName));
  }

  function daysText(days) {
    if (days.kind === "weekdays") return weekdaysText(days.weekdays);
    if (days.kind === "monthly") return t("activities.rhythm.monthly", { day: days.day });
    const anyDate = `2024-${String(days.month).padStart(2, "0")}-${String(days.day).padStart(2, "0")}`;
    return t("activities.rhythm.yearly", { date: formatDay(anyDate, locale.value, { day: "numeric", month: "long" }) });
  }

  function timesText(times) {
    return times.step ? t(`activities.rhythm.${times.kind}`, times.step) : t(`activities.rhythm.${times.kind}`);
  }

  function rhythmText(cron) {
    if (!cron) return t("activities.rhythm.single");
    const description = describeCron(cron);
    if (!description) return t("activities.rhythm.custom");

    const { days, times } = description;
    const parts = [];
    if (days.kind !== "daily") parts.push(daysText(days));
    if (times.kind !== "once") parts.push(timesText(times));
    return capitalize(parts.join(", ") || t("activities.rhythm.daily"));
  }

  function timeText(timestamp) {
    const hour = Number(timestamp.slice(11, 13));
    const minute = timestamp.slice(14, 16);
    return t(minute === "00" ? "activities.time.fullHour" : "activities.time.exact", { hour, minute });
  }

  function dayText(day, today) {
    const offset = daysBetween(today, day);
    if (offset === 0 || offset === 1) {
      return capitalize(new Intl.RelativeTimeFormat(locale.value, { numeric: "auto" }).format(offset, "day"));
    }
    if (offset > 1 && offset < 7) return formatDay(day, locale.value, { weekday: "long" });
    const year = day.slice(0, 4) === today.slice(0, 4) ? undefined : "numeric";
    return formatDay(day, locale.value, { day: "numeric", month: "long", year });
  }

  const dateText = (timestamp, now) =>
    t("activities.time.date", { day: dayText(dayOf(timestamp), dayOf(now)), time: timeText(timestamp) });

  return { rhythmText, timeText, dateText };
}
