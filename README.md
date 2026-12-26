# Quotes Scraper

A Python script that scrapes all 100 quotes from [quotes.toscrape.com](https://quotes.toscrape.com) (a practice site built for learning web scraping), groups them by author, and adds each author's birth date from their own page. The result is saved as a JSON file.

## What it collects

For each of the 50 authors:

| Field | Description |
|---|---|
| `born` | Birth date, taken from the author's own page |
| `quotes` | List of that author's quotes, each with `text` and `tags` |

Output file: `sc_quotes.json`

Example (shortened):

```json
{
    "Albert Einstein": {
        "born": "March 14, 1879",
        "quotes": [
            {
                "text": "“The world as we have created it is a process of our thinking. It cannot be changed without changing our thinking.”",
                "tags": ["change", "deep-thoughts", "thinking", "world"]
            }
        ]
    }
}
```

A quote with no tags has an empty list.

## How to run

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scraper.py
```

On macOS or Linux, activate with `source .venv/bin/activate` instead.

## What it does

- Follows the "next" link until there are no more pages.
- For each quote, visits the author's page to read the birth date, and fetches each author's page only once.
- Uses a `requests.Session` with a timeout on every request.
- Retries a failed page up to 3 times before stopping.
- Checks the HTTP status, so an error page is never parsed as a real one.
- Turns relative links into full URLs with `urljoin`.
- Logs any quote it cannot parse and carries on with the rest.
- Writes the JSON as UTF-8 with the original curly quote marks kept readable.
- Prints a summary at the end: pages scraped, quotes found, authors found, failures. It warns if the quote count is not 100.

## Limitations

- Built for this one site's HTML structure. Another site needs different selectors.
- The count check expects exactly 100 quotes.
- If a page or an author page fails 3 times, the script stops and saves only what it has collected so far. It cannot resume.

## Built with

Python, requests, Beautiful Soup (lxml parser), json
