def update(p, correct):
    # оновлення оцінки
    return p if correct else 1 - p
