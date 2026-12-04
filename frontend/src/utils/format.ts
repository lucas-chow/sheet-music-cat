/** Display helpers (DEV-FMT-03). The dates arrive as UTC ISO 8601. */

const DATE_TIME_FORMAT = new Intl.DateTimeFormat("en-HK", {
  dateStyle: "medium",
  timeStyle: "short",
  timeZone: "Asia/Hong_Kong",
});

/** Format a UTC timestamp as a Hong Kong date and time. */
export function formatDateTime(isoTimestamp: string): string {
  return DATE_TIME_FORMAT.format(new Date(isoTimestamp));
}

/**
 * Format a UTC timestamp as a Hong Kong date.
 *
 * A timestamp that is missing or unreadable is shown as a dash, because
 * formatting an invalid date throws.
 */
export function formatDate(isoTimestamp: string): string {
  const date = new Date(isoTimestamp);
  if (!isoTimestamp || Number.isNaN(date.getTime())) {
    return "-";
  }
  return new Intl.DateTimeFormat("en-HK", {
    dateStyle: "medium",
    timeZone: "Asia/Hong_Kong",
  }).format(date);
}

/** Show an empty value as a dash (DEV-FMT-06). */
export function formatValue(value: string | number | null | undefined): string {
  if (value === null || value === undefined || value === "") {
    return "-";
  }
  return String(value);
}
