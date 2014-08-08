from django import template
from django.template.defaultfilters import stringfilter

__author__ = 'zmbq'

register = template.Library()

_hundreds = 'קרשת'
_tens = 'יכלמנסעפצ'
_ones = 'אבגדהוזחטי'

@register.filter()
def heb_num(num):
    num = int(num)
    if num < 1:
        raise ValueError("Only positive numbers are allowed")
    if num >= 10000:
        raise ValueError("No more than 9,999 please")
    text = ""
    if num > 999:
        text += heb_num(num / 1000) + "'"

    while num > 99:
        hundreds = min(int(num/100), 4)
        text += _hundreds[hundreds - 1]
        num -= 100 * hundreds

    if num > 9:
        if num==15:
            text += 'טו'
            num -= 15
        elif num==16:
            text += 'טז'
            num -= 16
        else:
            tens = int(num / 10)
            text += _tens[tens - 1]
            num -= 10 * tens

    if num >= 1:
        text += _ones[num - 1]

    return text

@register.filter
@stringfilter
def heb_to_num(heb):
    num = 0
    for let in heb:
        if let in ('"', "'"):
            continue

        if let in _hundreds:
            num += 100 * (1 + _hundreds.index(let))
        elif let in _tens:
            num += 10 * (1 + _tens.index(let))
        elif let in _ones:
            num += 1 + _ones.index(let)
        else:
            raise ValueError("Unexpected letter '%s'" % let)
    return num