__author__='zmbq'

_tens = 'יכלמנסעפצ'
_ones = 'אבגדהוזחט'

def num_to_heb(number):
    text = ''
    if number > 99:
        text = 'ק'
        number -= 100
    if number==15:
        text += 'טו'
        return text
    elif number==16:
        text+='טז'
        return text
    if number > 9:
        tens = int(number/10)
        text += _tens[tens-1]
    ones = number % 10
    if ones:
        text += _ones[ones-1]
    return text
