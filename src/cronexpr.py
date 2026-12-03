"""Five-field cron expressions in local time.

Fields are minute, hour, day of month, month, day of week.
A star matches every value. Day-of-month and day-of-week combine the way
standard cron does: when both are restricted, either one is enough.
"""

from datetime import timedelta


class CronError(ValueError):
    """Raised when a cron expression cannot be used."""


_MONTHS = {
    "JAN": 1,
    "FEB": 2,
    "MAR": 3,
    "APR": 4,
    "MAY": 5,
    "JUN": 6,
    "JUL": 7,
    "AUG": 8,
    "SEP": 9,
    "OCT": 10,
    "NOV": 11,
    "DEC": 12,
}
_DAYS = {"SUN": 0, "MON": 1, "TUE": 2, "WED": 3, "THU": 4, "FRI": 5, "SAT": 6}


class CronExpression:
    def __init__(self, expression, minutes, hours, days, months, weekdays, day_star, weekday_star):
        self.expression = expression
        self.minutes = minutes
        self.hours = hours
        self.days = days
        self.months = months
        self.weekdays = weekdays
        self.day_star = day_star
        self.weekday_star = weekday_star

    def matches(self, when):
        if when.minute not in self.minutes or when.hour not in self.hours:
            return False
        if when.month not in self.months:
            return False
        # Cron Sunday is 0. Python Monday is 0.
        weekday = (when.weekday() + 1) % 7
        day_ok = when.day in self.days
        weekday_ok = weekday in self.weekdays
        if self.day_star and self.weekday_star:
            return True
        if self.day_star:
            return weekday_ok
        if self.weekday_star:
            return day_ok
        return day_ok or weekday_ok


def _token(text, low, high, names):
    key = text.strip().upper()
    if names and key in names:
        value = names[key]
    else:
        try:
            value = int(text)
        except ValueError as error:
            raise CronError(text) from error
    if value < low or value > high:
        raise CronError(text)
    return value


def _field(expr, low, high, names=None):
    values = set()
    for part in expr.split(","):
        part = part.strip()
        if not part:
            raise CronError(expr)
        step = 1
        if "/" in part:
            base, step_text = part.split("/", 1)
            try:
                step = int(step_text)
            except ValueError as error:
                raise CronError(expr) from error
            if step <= 0:
                raise CronError(expr)
        else:
            base = part
        if base == "*":
            start, end = low, high
        elif "-" in base:
            left, right = base.split("-", 1)
            start = _token(left, low, high, names)
            end = _token(right, low, high, names)
            if start > end:
                raise CronError(expr)
        else:
            start = end = _token(base, low, high, names)
        values.update(range(start, end + 1, step))
    if not values:
        raise CronError(expr)
    return values


def compile_cron(expression):
    text = " ".join(str(expression).strip().split())
    parts = text.split(" ")
    if len(parts) != 5:
        raise CronError(expression)
    weekdays = _field(parts[4], 0, 7, _DAYS)
    if 7 in weekdays:
        weekdays.add(0)
        weekdays.discard(7)
    return CronExpression(
        text,
        _field(parts[0], 0, 59),
        _field(parts[1], 0, 23),
        _field(parts[2], 1, 31),
        _field(parts[3], 1, 12, _MONTHS),
        weekdays,
        parts[2] == "*",
        parts[4] == "*",
    )


def previous_slot(expression, now, horizon_days=366):
    """Latest local minute at or before now that the expression matches."""
    parsed = compile_cron(expression) if not isinstance(expression, CronExpression) else expression
    slot = now.replace(second=0, microsecond=0)
    limit = slot - timedelta(days=horizon_days)
    minutes = tuple(sorted(parsed.minutes))
    while slot >= limit:
        if slot.minute not in parsed.minutes:
            earlier = [minute for minute in minutes if minute < slot.minute]
            chosen = earlier[-1] if earlier else minutes[-1]
            if earlier:
                slot = slot.replace(minute=chosen)
            else:
                slot = (slot - timedelta(hours=1)).replace(minute=chosen)
            continue
        if parsed.matches(slot):
            return slot
        earlier = [minute for minute in minutes if minute < slot.minute]
        if earlier:
            slot = slot.replace(minute=earlier[-1])
        else:
            slot = (slot - timedelta(hours=1)).replace(minute=minutes[-1])
    return None


def next_future_slot(expression, now, horizon_days=366):
    """First local minute strictly after now that the expression matches."""
    parsed = compile_cron(expression) if not isinstance(expression, CronExpression) else expression
    slot = now.replace(second=0, microsecond=0) + timedelta(minutes=1)
    limit = now + timedelta(days=horizon_days)
    minutes = tuple(sorted(parsed.minutes))
    while slot <= limit:
        if slot.minute not in parsed.minutes:
            later = [minute for minute in minutes if minute > slot.minute]
            if later:
                slot = slot.replace(minute=later[0], second=0, microsecond=0)
            else:
                slot = (slot + timedelta(hours=1)).replace(minute=minutes[0], second=0, microsecond=0)
            continue
        if parsed.matches(slot) and slot > now:
            return slot
        later = [minute for minute in minutes if minute > slot.minute]
        if later:
            slot = slot.replace(minute=later[0], second=0, microsecond=0)
        else:
            slot = (slot + timedelta(hours=1)).replace(minute=minutes[0], second=0, microsecond=0)
    return None
