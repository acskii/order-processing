from datetime import date


def expiry_is_valid(expiry):
    """Return True if expiry is a real MM/YY date that hasn't passed."""
    try:
        month, year = expiry.split("/")   # "12/30" becomes "12" and "30"
        month = int(month)                # 12
        year = 2000 + int(year)           # 2030
    except ValueError:
        return False                      # not a date, like "abc"

    # month less than 1 or more than 12 -> return False
    if month<1 or month>12:
        return False

    today = date.today()

    # the card's year is before this year -> return False
    if year<today.year:
        return False

    # same year, but the card's month is before this month -> return False
    if year==today.year and month<today.month:
        return False

    return True