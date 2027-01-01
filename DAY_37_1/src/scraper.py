from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
import requests
from bs4 import BeautifulSoup


def validate_public_url(url):
    parsed = urlparse(url)

    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("A valid HTTP or HTTPS URL is required.")

    return True


def extract_html_tables(html, max_rows=5000):
    if not isinstance(html, str) or not html.strip():
        raise ValueError("HTML content cannot be empty.")

    if not isinstance(max_rows, int) or max_rows <= 0:
        raise ValueError("max_rows must be a positive integer.")

    soup = BeautifulSoup(html, "html.parser")
    extracted_tables = []

    for table in soup.find_all("table"):
        rows = table.find_all("tr")

        if not rows:
            continue

        headers = [
            cell.get_text(" ", strip=True)
            for cell in rows[0].find_all(["th", "td"])
        ]

        if not headers:
            continue

        records = []

        for row in rows[1:]:
            values = [
                cell.get_text(" ", strip=True)
                for cell in row.find_all(["th", "td"])
            ]

            if not values:
                continue

            if len(values) < len(headers):
                values.extend([""] * (len(headers) - len(values)))

            records.append(values[:len(headers)])

            if len(records) >= max_rows:
                break

        if records:
            safe_headers = []
            for index, header in enumerate(headers):
                safe_headers.append(header or f"column_{index + 1}")

            frame = pd.DataFrame(records, columns=safe_headers)
            extracted_tables.append(frame)

    return extracted_tables


def scrape_public_tables(
    url,
    output_dir,
    timeout=15,
    max_rows=5000,
    user_agent="MovieRecommendationResearchBot/1.0"
):
    validate_public_url(url)

    headers = {"User-Agent": user_agent}

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=timeout
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"Could not retrieve public page: {exc}") from exc

    tables = extract_html_tables(response.text, max_rows=max_rows)

    if not tables:
        raise ValueError("No structural HTML tables were found on the page.")

    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)

    saved_files = []

    for index, table in enumerate(tables, start=1):
        output_path = directory / f"table_{index}.csv"
        table.to_csv(output_path, index=False)
        saved_files.append(str(output_path))

    return {
        "table_count": len(tables),
        "row_count": sum(len(table) for table in tables),
        "files": saved_files
    }
