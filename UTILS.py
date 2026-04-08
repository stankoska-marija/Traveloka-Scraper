from datetime import datetime
import json


def calculate_nights(input_dict):
    check_in = datetime.strptime(input_dict["date_from"], "%d-%m-%Y").date()
    check_out = datetime.strptime(input_dict["date_to"], "%d-%m-%Y").date()
    return (check_out - check_in).days


def _parse_date_parts(date_str):
    day, month, year = date_str.split("-")
    return {"day": day, "month": month, "year": year}


def create_deeplink(input_dict):
    nights = calculate_nights(input_dict)
    return (
        f"https://www.traveloka.com/en-en/hotel/detail?spec="
        f"{input_dict['date_from']}.{input_dict['date_to']}."
        f"{nights}.{input_dict['num_of_rooms']}.HOTEL.{input_dict['hotel_id']}"
    )


def create_payload(input_dict):
    url = create_deeplink(input_dict)
    nights = calculate_nights(input_dict)
    check_in = _parse_date_parts(input_dict["date_from"])
    check_out = _parse_date_parts(input_dict["date_to"])

    return {
        "fields": [],
        "data": {
            "contexts": {
                "hotelDetailURL": url,
                "bookingId": None,
                "sourceIdentifier": "HOTEL_DETAIL",
                "shouldDisplayAllRooms": False,
                "marketingContextCapsule": {
                    "page_full_url": url,
                    "client_user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:135.0) Gecko/20100101 Firefox/135.0",
                },
            },
            "prevSearchId": "undefined",
            "numInfants": 0,
            "ccGuaranteeOptions": {
                "ccInfoPreferences": ["CC_TOKEN", "CC_FULL_INFO"],
                "ccGuaranteeRequirementOptions": ["CC_GUARANTEE"],
            },
            "rateTypes": ["PAY_NOW", "PAY_AT_PROPERTY"],
            "isJustLogin": False,
            "isReschedule": False,
            "preview": False,
            "monitoringSpec": {"referrer": ""},
            "hotelId": input_dict["hotel_id"],
            "currency": input_dict["price_currency"],
            "labelContext": {},
            "isExtraBedIncluded": True,
            "hasPromoLabel": False,
            "supportedRoomHighlightTypes": ["ROOM"],
            "checkInDate": check_in,
            "checkOutDate": check_out,
            "numOfNights": nights,
            "numAdults": int(input_dict["num_of_adults"]),
            "numRooms": int(input_dict["num_of_rooms"]),
            "numChildren": int(input_dict["num_of_children"]),
            "childAges": [],
            'tid': '40c96489-fb67-45c3-81ab-2cfa8df86a1c',
        },
        "clientInterface": "desktop",
    }


def get_nested(data, path, default=None):
    for key in path.split("."):
        if not isinstance(data, dict) or key not in data:
            return default
        data = data[key]
    return data


def get_amount(data, path):
    value = get_nested(data, path)
    return str(value) if value is not None else None


def print_to_file(file_name, data):
    with open(file_name, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print("Saved to file!")