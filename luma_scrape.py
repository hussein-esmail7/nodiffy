'''
luma_scrape.py
Hussein Esmail
Created: 2026 12 26 (Sat)
Updated: 2026 12 26 (Sat)
Description: A scraper designed just to scrape Luma sites
'''

import json
from datetime import datetime
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

import sys

# ========= VARIABLES ===========
PROGRAM_NAME = "FILL IN PROGRAM NAME HERE" # TODO: Program name here
__author__ = "Hussein Esmail"
__version__ = "0.1.0"
__email__ = "contact@husseinesmail.xyz"

# ========= COLOR CODES =========
color_end               = '\033[0m'
color_darkgrey          = '\033[90m'
color_red               = '\033[91m'
color_green             = '\033[92m'
color_yellow            = '\033[93m'
color_blue              = '\033[94m'
color_pink              = '\033[95m'
color_cyan              = '\033[96m'
color_white             = '\033[97m'
color_grey              = '\033[98m'

# ========= COLORED STRINGS =========
str_prefix_q            = f"[{color_pink}Q{color_end}]\t "
str_prefix_y_n          = f"[{color_pink}y/n{color_end}]"
str_prefix_err          = f"[{color_red}ERROR{color_end}]\t "
str_prefix_done         = f"[{color_green}DONE{color_end}]\t "
str_prefix_info         = f"[{color_cyan}INFO{color_end}]\t "
error_neither_y_n = f"{str_prefix_err} Please type 'yes' or 'no'"

def find_events(node):
    """Walk the JSON and yield every dict that looks like an event."""
    if isinstance(node, dict):
        if "name" in node and "start_at" in node:
            yield node
        for value in node.values():
            yield from find_events(value)
    elif isinstance(node, list):
        for item in node:
            yield from find_events(item)

def main(url: str):
    # Local variables
    # url = "https://luma.com/quietsmile"

    if "luma.com" not in url.lower():
        raise ValueError("Not a luma.com URL.")

    # Datetime format
    datetime_format = "%Y %m %d (%a) %I:%M %p"
    # Fallback strings in case any values are empty, or NoneType
    missing_name = "Missing: Event Name"
    missing_end_at = "Missing: End Time"
    missing_address = "" # This is the location name. Not required for a proper street address
    missing_short_address = "" # Street address. May be possible to still locate: Ex. "Union Station" does not have an offical street address
    missing_city = "Missing: City"
    missing_maps_url = "Missing: Maps URL"

    # Get data from website
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    script = soup.find("script", id="__NEXT_DATA__")
    if script is None or script.string is None:
        raise SystemExit("No __NEXT_DATA__ data found")
    else:
        data = json.loads(script.string)

    # Convert it to a usable dictionary
    events = []
    for event in find_events(data):

        # Make Luma URL
        if event["url"] is not None:
            url_luma = "https://luma.com/" + event["url"]
        else: url_luma = "Missing: Luma URL"

        # Make the Maps URL (Apple or Google)
        if event["geo_address_info"]["apple_maps_place_id"] is not None:
            url_maps = "https://maps.apple.com/place?place-id=" + event["geo_address_info"]["apple_maps_place_id"]
        elif event["geo_address_info"]["place_id"] is not None:
            # TODO: When an Apple Maps ID does not exist (apple_maps_place_id), a Google Maps ID might (place_id)
            #       Making a Google Maps URL format: 
            #       https://www.google.com/maps/search/?api=1&query=43.6682821%2C-79.3998421&query_place_id=ChIJzVoPu7w0K4gRZZZFD1SQ4Pc
            #       Requires coordinates and place_id
            url_maps = "TODO: Google Maps URL" # NOTE: Temporary until this part of the program is written
        else:
            url_maps = missing_maps_url

        # Making the new dictionary in the format I want
        #   N24-P032
        #   keyed to remove duplicates
        #   Returns in chronological order as long as Luma returns data chronoglogically
        events.append({'name': event["name"] or missing_name, 
                        'start_at': event["start_at"], # Will always be present, no fallback
                        'end_at':  event["end_at"] or missing_end_at,
                        'timezone': event["timezone"], # Will always be present, no fallback
                        'address': event["geo_address_info"]["address"] or missing_address,
                        'short_address': event["geo_address_info"]["short_address"] or missing_short_address,
                        'city': event["geo_address_info"]["city"] or missing_city,
                        'url_luma': url_luma,
                        'url_maps': url_maps    
                    })

    # For every event, sorted chronologically
    # for event in sorted(events.values(), key=lambda e: e["start_at"]):
    to_return = []
    for event in events:
        start = datetime.fromisoformat(event["start_at"].replace("Z", "+00:00")) # 2026-12-29 23:00:00+00:00
        start_local = start.astimezone(ZoneInfo(event["timezone"])) # 2026-12-29 18:00:00-05:00 (for America/Toronto)
        start_final = start_local.strftime(datetime_format) # 2026 12 29 (Tue) 06:00 PM (for %Y %m %d (%a) %I:%M %p format)

        end = datetime.fromisoformat(event["end_at"].replace("Z", "+00:00")) # 2026-12-29 23:00:00+00:00
        end_local = end.astimezone(ZoneInfo(event["timezone"])) # 2026-12-29 18:00:00-05:00 (for America/Toronto)
        end_final = end_local.strftime(datetime_format) # 2026 12 29 (Tue) 06:00 PM (for %Y %m %d (%a) %I:%M %p format)

        to_return.append(f"{event["name"]}")
        to_return.append(f"\tStart: {start_final}")
        to_return.append(f"\tEnd: {end_final}")
        # to_return.append(f"\tTime Zone: {event["timezone"]}")
        to_return.append(f"\tAddress: {event["address"]}, {event["short_address"]}")
        to_return.append(f"\tURL: {event["url_luma"]}")
        to_return.append(f"\tMaps URL: {event["url_maps"]}")
    return "\n".join(to_return)

# if __name__ == "__main__":
#     sys.exit(main("https://luma.com/quietsmile"))
#     # Exit the program, returning the return code of main() - can be 1, 0, etc