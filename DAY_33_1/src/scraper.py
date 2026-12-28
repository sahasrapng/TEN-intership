
import time
import requests
import pandas as pd

from bs4 import BeautifulSoup


def scrape_tables(urls, timeout=15, delay=1, user_agent="EventTicketResearchBot/1.0"):
    if not isinstance(urls, list):
        raise ValueError("target_urls must be a list")

    headers = {"User-Agent": user_agent}
    records = []

    for url in urls:
        if not isinstance(url, str) or not url.startswith(("https://", "http://")):
            raise ValueError(f"Invalid URL: {url}")

        try:
            response = requests.get(
                url,
                headers=headers,
                timeout=timeout
            )
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            for table_index, table in enumerate(soup.find_all("table")):
                rows = table.find_all("tr")

                if not rows:
                    continue

                header_cells = rows[0].find_all(["th", "td"])
                headers_list = [
                    cell.get_text(" ", strip=True) or f"column_{i}"
                    for i, cell in enumerate(header_cells)
                ]

                for row_index, row in enumerate(rows[1:], start=1):
                    cells = row.find_all(["th", "td"])
                    values = [
                        cell.get_text(" ", strip=True)
                        for cell in cells
                    ]

                    if not values:
                        continue

                    record = {
                        "source_url": url,
                        "table_index": table_index,
                        "row_index": row_index
                    }

                    for i, value in enumerate(values):
                        key = (
                            headers_list[i]
                            if i < len(headers_list)
                            else f"column_{i}"
                        )
                        record[f"field_{i}_{key[:50]}"] = value

                    record["raw_row"] = " | ".join(values)
                    records.append(record)

            time.sleep(max(0, delay))

        except requests.RequestException as error:
            raise RuntimeError(
                f"Unable to scrape {url}: {error}"
            ) from error

    return pd.DataFrame(records)
