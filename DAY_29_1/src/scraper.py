import time
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


def validate_url(url):
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")

    if not parsed.netloc or parsed.username or parsed.password:
        raise ValueError("Invalid public portal URL.")

    return True


def extract_tables(html, source_url):
    if not isinstance(html, str) or not html.strip():
        raise ValueError("HTML content cannot be empty.")

    soup = BeautifulSoup(html, "lxml")
    records = []

    for table_index, table in enumerate(soup.find_all("table")):
        rows = table.find_all("tr")

        if not rows:
            continue

        header_row = rows[0]
        headers = [
            cell.get_text(" ", strip=True)
            for cell in header_row.find_all(["th", "td"])
        ]

        if not headers or not any(headers):
            continue

        headers = [
            header if header else f"column_{i}"
            for i, header in enumerate(headers)
        ]

        for row in rows[1:]:
            cells = [
                cell.get_text(" ", strip=True)
                for cell in row.find_all(["th", "td"])
            ]

            if not cells or not any(cells):
                continue

            # Ignore rows with a different number of cells.
            if len(cells) != len(headers):
                continue

            record = dict(zip(headers, cells))
            record["source_url"] = source_url
            record["table_index"] = table_index

            records.append(record)

    return records


def scrape_url(url, timeout=15, user_agent="JobBoardResearchBot/1.0"):
    validate_url(url)

    headers = {
        "User-Agent": user_agent,
        "Accept": "text/html"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=timeout
    )

    response.raise_for_status()

    content_type = response.headers.get(
        "Content-Type", ""
    ).lower()

    if "text/html" not in content_type:
        raise ValueError("Target URL did not return HTML.")

    return extract_tables(response.text, url)


def scrape_multiple_urls(
    urls,
    record_limit=85000,
    timeout=15,
    delay=2,
    user_agent="JobBoardResearchBot/1.0"
):
    if not isinstance(record_limit, int) or record_limit < 1:
        raise ValueError("Record limit must be positive.")

    if delay < 0:
        raise ValueError("Request delay cannot be negative.")

    all_records = []

    for index, url in enumerate(urls):
        if len(all_records) >= record_limit:
            break

        try:
            records = scrape_url(
                url,
                timeout=timeout,
                user_agent=user_agent
            )

            remaining = record_limit - len(all_records)

            all_records.extend(records[:remaining])

        except requests.RequestException as error:
            print(f"Request failed for {url}: {error}")

        except ValueError as error:
            print(f"Invalid response from {url}: {error}")

        if index < len(urls) - 1 and len(all_records) < record_limit:
            time.sleep(delay)

    return all_records
