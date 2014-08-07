from django import template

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
