def classify_price(price):
    """Phân loại game theo mức giá bán USD."""
    if price == 0:
        return 'Free'
    elif price < 5:
        return 'Under 5 USD'
    elif price <= 15:
        return '5-15 USD'
    else:
        return 'Over 15 USD'


def calculate_total_reviews(positive, negative):
    """Tính tổng số lượt đánh giá của game."""
    return positive + negative