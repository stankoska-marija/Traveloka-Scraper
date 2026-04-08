import json

from API_CLIENT import TravelokaAPIClient
from UTILS import create_payload, create_deeplink, get_amount, get_nested


def get_rooms(input_dict):
    payload = create_payload(input_dict)
    url = create_deeplink(input_dict)
    api = TravelokaAPIClient()
    api.intercept_browser_context(url)
    response = api.fetch_rooms_api(
        "https://www.traveloka.com/api/v2/hotel/search/rooms", payload
    )
    return json.loads(response.text)


def _extract_breakfast(item):
    display = item.get("displayNumBreakfastIncluded")
    if display:
        return display
    flag = item.get("isBreakfastIncluded")
    if flag is True:
        return "Breakfast Included"
    if flag is False:
        return "Breakfast Not Included"
    return ""


def _extract_cancellation(item):
    return (
        get_nested(item, "roomCancellationPolicy.cancellationPolicyLabel")
        or get_nested(item, "cancellationPolicyDisplay.label")
        or item.get("roomInventoryGroupCancellationPolicy")
        or ""
    )


def _extract_prices(item):
    final_price = item.get("finalPrice", {})
    strike_price = item.get("finalStrikethroughPrice", {})
    is_discounted = bool(item.get("strikethroughDisplayFlag"))

    total_block = get_nested(final_price, "totalPriceRateDisplay", {})
    night_block = get_nested(final_price, "perRoomPerNightDisplay", {})
    rate_block = item.get("rateDisplay", {})
    price_block = total_block or night_block or rate_block

    currency = (
        get_amount(price_block, "totalFare.currency")
        or get_amount(price_block, "inclusiveFinalPrice.currency")
        or ""
    )
    shown_price = (
        get_amount(price_block, "inclusiveFinalPrice.amount")
        or get_amount(price_block, "totalFare.amount")
        or ""
    )
    net_price = (
        get_amount(price_block, "exclusiveFinalPrice.amount")
        or get_amount(price_block, "baseFare.amount")
        or ""
    )
    total_price = get_amount(price_block, "totalFare.amount") or shown_price

    taxes_amount = ""
    if net_price and total_price:
        try:
            taxes_amount = str(int(total_price) - int(net_price))
        except ValueError:
            pass

    original_price = ""
    if is_discounted:
        strike_block = (
            get_nested(strike_price, "totalPriceRateDisplay")
            or get_nested(strike_price, "perRoomPerNightDisplay")
            or {}
        )
        original_price = (
            get_amount(strike_block, "inclusiveFinalPrice.amount")
            or get_amount(strike_block, "totalFare.amount")
            or ""
        )

    per_stay = {}
    if total_block:
        per_stay = {
            "shown_price_per_stay": get_amount(total_block, "inclusiveFinalPrice.amount") or "",
            "net_price_per_stay": get_amount(total_block, "exclusiveFinalPrice.amount") or "",
            "total_price_per_stay": get_amount(total_block, "totalFare.amount") or "",
        }

    return {
        "currency": currency,
        "shown_price": shown_price,
        "total_price": total_price,
        "taxes_amount": taxes_amount,
        "original_price": original_price,
        "per_stay": per_stay,
    }


def parse_rooms(rooms_dict):
    result = []
    recommended_entries = get_nested(rooms_dict, "data.recommendedEntries", [])

    for room in recommended_entries:
        room_name = room.get("name") or room.get("caption") or room.get("description") or ""

        for item in room.get("hotelRoomInventoryList", []):
            rate_name = item.get("inventoryName", "")
            guests = int(item.get("maxOccupancy", 0) or 0) + int(item.get("maxChildOccupancy", 0) or 0)
            prices = _extract_prices(item)

            entry = {
                "room_name": room_name or rate_name,
                "rate_name": rate_name,
                "number_of_guests": str(guests),
                "cancellation_policy": _extract_cancellation(item),
                "breakfast": _extract_breakfast(item),
                "price": prices["shown_price"],
                "currency": prices["currency"],
                "total_taxes": prices["taxes_amount"],
                "total_price": prices["total_price"],
            }

            if prices["original_price"]:
                entry["original_price"] = prices["original_price"]

            if prices["per_stay"]:
                entry.update(prices["per_stay"])

            result.append(entry)

    return result