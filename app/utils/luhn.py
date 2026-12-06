"""Luhn algorithm for credit card number validation."""


def luhn_check(card_number: str) -> bool:
    """Validate a credit card number using the Luhn algorithm.

    Args:
        card_number: Card number string (digits only, may contain spaces/dashes).

    Returns:
        True if the card number passes the Luhn check, False otherwise.
    """
    # Remove spaces and dashes
    cleaned = card_number.replace(' ', '').replace('-', '')

    # Check if all characters are digits
    if not cleaned.isdigit():
        return False

    # Luhn algorithm
    total = 0
    reverse_digits = cleaned[::-1]
    for i, digit in enumerate(reverse_digits):
        n = int(digit)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n

    return total % 10 == 0
