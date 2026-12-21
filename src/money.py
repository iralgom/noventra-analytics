from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN

CENT = Decimal("0.01")


def money(value):

    return Decimal(str(value)).quantize(
        CENT,
        rounding=ROUND_HALF_UP
    )


def money_floor(value):

    amount = Decimal(str(value))

    if amount < 0:
        raise ValueError("Importe negativo.")

    return amount.quantize(
        CENT,
        rounding=ROUND_DOWN
    )
