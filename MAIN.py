from EXTRACT import get_rooms, parse_rooms
from UTILS import print_to_file


def gather_input():
    return {
        "date_from": input("Check-in date (DD-MM-YYYY): ").strip(),
        "date_to": input("Check-out date (DD-MM-YYYY): ").strip(),
        "hotel_id": input("Hotel ID: ").strip(),
        "num_of_adults": input("Number of adults: ").strip(),
        "num_of_rooms": input("Number of rooms: ").strip(),
        "num_of_children": input("Number of children: ").strip(),
        "price_currency": input("Currency (e.g. USD): ").strip(),
    }


if __name__ == "__main__":
    input_dict = gather_input()
    rooms_dict = get_rooms(input_dict)
    result_dict = parse_rooms(rooms_dict)
    print_to_file("RESULT.json", result_dict)