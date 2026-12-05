from config import ALL_CATEGORIES, SORT_ASC, SORT_DESC


def get_categories(catalog):
    categories = sorted({product["category"] for product in catalog})
    return [ALL_CATEGORIES] + categories


def get_final_price(product):
    return product["final_price"]


def filter_and_sort(catalog, search_text, category, sort_mode):
    search_text = search_text.strip().lower()

    result = []
    for product in catalog:
        if category != ALL_CATEGORIES and product["category"] != category:
            continue
        name = product["name"].lower()
        description = (product["description"] or "").lower()
        if search_text and search_text not in name and search_text not in description:
            continue
        result.append(product)

    if sort_mode == SORT_ASC:
        result.sort(key=get_final_price)
    elif sort_mode == SORT_DESC:
        result.sort(key=get_final_price, reverse=True)
    return result