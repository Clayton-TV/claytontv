"""Shared page-number handling for catalogue listings."""


def get_page(paginator, number):
    """Return a valid page for any ``?page=`` value.

    Malformed and below-range values serve page 1; above-range values serve the
    last page. (``Paginator.get_page`` alone sends below-range values to the
    *last* page, which is surprising for ``?page=0`` / ``?page=-1``.)
    """
    try:
        number = int(number)
    except (TypeError, ValueError):
        number = 1
    return paginator.get_page(max(1, number))
