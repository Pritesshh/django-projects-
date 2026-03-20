from django import template
from datetime import date, timedelta
import calendar

register = template.Library()


@register.filter
def subtract(value, arg):
    try:
        return int(value) - int(arg)
    except (ValueError, TypeError):
        return 0


@register.filter
def multiply(value, arg):
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0


@register.filter
def percentage(value, total):
    try:
        if int(total) == 0:
            return 0
        return int((int(value) / int(total)) * 100)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0


@register.filter
def get_item(dictionary, key):
    if isinstance(dictionary, dict):
        return dictionary.get(str(key), [])
    return []


@register.filter
def format_weight(value):
    try:
        v = float(value)
        if v == int(v):
            return str(int(v))
        return f"{v:.1f}"
    except (ValueError, TypeError):
        return "0"


@register.simple_tag
def calendar_weeks(year, month):
    cal = calendar.Calendar(firstweekday=0)
    weeks = cal.monthdayscalendar(year, month)
    return weeks


@register.filter
def day_has_data(day_data_dict, day):
    if isinstance(day_data_dict, dict):
        return day in day_data_dict
    return False