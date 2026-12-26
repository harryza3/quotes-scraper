import requests, bs4, time, json
from urllib.parse import urljoin
from requests.exceptions import RequestException

url = "https://quotes.toscrape.com"
data = {}
failures = []
page_count = 0
page_success = 0
author_page_count = 0
author_page_success = 0
quotes_count = 0
stop = False
session = requests.Session()
session.headers.update(
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
)

while url:
    page_count += 1
    res = None
    for attempt in range(3):
        try:
            res = session.get(url, timeout=20)
            res.raise_for_status()
            page_success += 1
            break
        except RequestException as e:
            print(f"Page {page_count} attempt {attempt+1} failed: {e}")
            time.sleep(5)

    if res is None or page_success != page_count:
        print(f"Page {page_count} failed after 3 attempts. Stopping.")
        failures.append((page_count, quotes_count, url))
        break

    res.encoding = "utf-8"
    soup = bs4.BeautifulSoup(res.text, "lxml")
    quotes = soup.select(".quote")
    for quote in quotes:
        quotes_count += 1
        try:
            text_raw = quote.select_one(".text")
            text = text_raw.get_text()
            tags_raw = quote.select(".tags .tag")
            tags = []
            for tag in tags_raw:
                clean_tag = tag.get_text()
                tags.append(clean_tag)
            author_name_raw = quote.select_one(".author")
            author_name = author_name_raw.get_text()
            author_link = quote.select_one("span a")
            author_url = urljoin(res.url, author_link.get("href"))
            if not author_name in data:
                author_page_count += 1
                author_res = None
                for new_attempt in range(3):
                    try:
                        author_res = session.get(author_url, timeout=20)
                        author_res.raise_for_status()
                        author_page_success += 1
                        break
                    except RequestException as e:
                        print(f"Author page of {author_name} attempt {new_attempt+1} failed: {e}")
                        time.sleep(5)
                if author_res is None or author_page_success != author_page_count:
                    print(f"Author page of {author_name} failed after 3 attempts. Stopping.")
                    stop = True
                    failures.append((author_page_count, url))
                    break
                
                author_res.encoding = "utf-8"
                author_soup = bs4.BeautifulSoup(author_res.text, "lxml")
                author_birthday = author_soup.select_one(".author-born-date")
                birthday = author_birthday.get_text()
                data[author_name] = {"born": birthday, "quotes": []}
            new_quote = {"text": text, "tags": tags}
            data[author_name]["quotes"].append(new_quote)
        except (AttributeError, KeyError, ValueError) as e:
            failures.append((quotes_count, url, str(e)))
            print(f"Quote {quotes_count} failed: {e}")

    if stop:
        break
    next_link = soup.select_one("li.next a")
    if next_link is None:
        url = None
    else:
        url = urljoin(res.url, next_link.get("href"))
    time.sleep(1)

with open("sc_quotes.json", "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4, ensure_ascii=False)

total = sum(len(a["quotes"]) for a in data.values())            
print(f"\nPages scraped: {page_success}")
print(f"Quotes found: {quotes_count}")
print(f"Authors found: {len(data)}")
print(f"Failures: {len(failures)}")
if total != 100:
    print("WARNING: expected 100 quotes")







