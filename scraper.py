import json
from bs4 import BeautifulSoup
import requests
import os
import time

base_dir = os.path.dirname(os.path.abspath(__file__))

SEEN_FILE = os.path.join(base_dir, 'data', 'seen_ads.json')
BASE_STUFF = os.path.join(base_dir, 'data', 'basestuff.json')
WHITE_LIST = os.path.join(base_dir, 'data', 'white_list.json')
BLACK_LIST = os.path.join(base_dir, 'data', 'black_list.json')
PRICE_FILE = os.path.join(base_dir, 'data', 'price_ranges.json')


if os.path.exists(WHITE_LIST):
    with open(WHITE_LIST, "r") as basefile:
        white_list = json.load(basefile)
else:
    white_list = set()
    with open(WHITE_LIST, "w") as basefile:
        json.dump(list(white_list), basefile)

if os.path.exists(SEEN_FILE):
    with open(SEEN_FILE, "r") as file:
        seen_ads = set(json.load(file))
else:
    seen_ads = set()

if os.path.exists(BASE_STUFF):
    with open(BASE_STUFF, "r") as basefile:
        base_stuff = json.load(basefile)
else:
    base_stuff = set()
    with open(BASE_STUFF, "w") as basefile:
        json.dump(list(base_stuff), basefile)

if os.path.exists(BLACK_LIST):
    with open(BLACK_LIST, "r") as basefile:
        blacklist_search_words = json.load(basefile)
else:
    blacklist_search_words = set()
    with open(BLACK_LIST, "w") as basefile:
        json.dump(list(blacklist_search_words), basefile)

if os.path.exists(PRICE_FILE):
    with open(PRICE_FILE, "r") as basefile:
        saved_price_ranges = json.load(basefile)
else:
    saved_price_ranges = set()
    with open(PRICE_FILE, "w") as basefile:
        json.dump(list(saved_price_ranges), basefile)

new_ads = []
lowercase_words = [word.lower() for word in white_list]
blacklist_lowercase_words = [word.lower() for word in blacklist_search_words]
searches = base_stuff["searchstuff"]
base_url = base_stuff["base_url"]
base_offset = base_stuff["base_offset"]
ads_to_save = []
old_search_word = ""
i = 0
ads_counted = 0

while i < len(searches):
    search = searches[i]
    print(old_search_word)
    current_search_word = search

    offset = 0

    if search not in saved_price_ranges:
        print(f"Unset search found: {search}")
        min_price = int(input(f"Min price for {search}: "))
        max_price = int(input(f"Max price for {search}: "))

        # store calibration under the search word
        saved_price_ranges[search] = {
            "min_price": min_price,
            "max_price": max_price
        }

        # save the whole dict back to file
        with open(PRICE_FILE, "w", encoding="utf-8") as basefile:
            json.dump(saved_price_ranges, basefile, indent=4, ensure_ascii=False)

    while True:
        if offset > 0:
            url = f"{base_url}{old_search_word}&minprice={saved_price_ranges[search]["min_price"]}&maxprice={saved_price_ranges[search]["max_price"]}&offset={offset}"
        else:
            url = f"{base_url}{search}&minprice={saved_price_ranges[search]["min_price"]}&maxprice={saved_price_ranges[search]["max_price"]}{base_offset}"
        response = requests.get(url)
        soup = BeautifulSoup(response.content, 'html.parser')

        ads = soup.find_all("li", class_="media")

        print(f"Scarping on: {url}, {len(ads)} ads")
        print(response)

        #GET DATA
        for ad in ads:
            ads_counted += 1

            link_tag = ad.find("a", href=True)
            if link_tag:
                full_url = link_tag["href"]
                anchor_text = link_tag.get_text(strip=True)
                anchor_html = str(link_tag)

            #SCRAPE
            uaid = ad.get("data-uaid")

            title_div = ad.find("div", class_="uad-col-title")
            price_div = ad.find("div", class_="uad-col-price")

            title_div = ad.find("div", class_="uad-col-title")
            title = "No title"

            if title_div:
                h1_tag = title_div.find("h1")
                if h1_tag:
                    a_tag = h1_tag.find("a")
                    if a_tag:
                        title = a_tag.get_text(strip=True)


            #title = title_div.get_text(strip=True) if title_div else "No title"
            price = price_div.get_text(strip=True) if price_div else "No price"
            #actual_price = int("".join(ch for ch in price if ch.isdigit()))

            old_search_word = search

            #FILTERS
            if price == "Keresem":
                continue

            if full_url in seen_ads:
                print("No new ads detected")
                continue

            if not any(word in title.lower() for word in lowercase_words):
                print("Unvalid ad")
                continue

            if any(word in title.lower() for word in blacklist_lowercase_words):
                print("Unvalid ad")
                continue

            print(saved_price_ranges[search])

            

            #NEW AD FOUND
            print(f"Found a new ad: TITLE: {title} | PRICE: {price} | URL: {full_url}")

            ads_to_save.append({"title": title, "price": price, "url": full_url})
            seen_ads.add(full_url)
            new_ads.append(full_url)

            requests.post("http://localhost:8000/new_ad", json={"title": title, "price": price, "url": full_url})

            with open(SEEN_FILE, "w", encoding="utf-8") as f:
                json.dump(list(seen_ads), f, ensure_ascii=False, indent=2)

        if ads_counted >= 100:
            offset += 100
            ads_counted = 0
            continue

        break

    time.sleep(3)
    i += 1