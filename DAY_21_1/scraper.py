
"""Public portal HTML table scraper."""

import ipaddress
import json
import socket
import time
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
import pandas as pd


USER_AGENT = (
    "StudentAttendancePortal/1.0 "
    "(Educational data extraction)"
)


def validate_public_url(url, allowed_domains):
    """Validate HTTPS URL and restrict scraping to allowed domains."""

    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL cannot be empty.")

    parsed = urlparse(url)

    if parsed.scheme != "https":
        raise ValueError("Only HTTPS URLs are allowed.")

    if not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Invalid public portal URL.")

    hostname = parsed.hostname.lower().rstrip(".")

    if hostname in {"localhost"} or hostname.endswith(".localhost"):
        raise ValueError("Local addresses cannot be scraped.")

    try:
        addresses = socket.getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM
        )

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                raise ValueError(
                    "Private or non-public IP addresses are not allowed."
                )

    except socket.gaierror as exc:
        raise ValueError("Unable to resolve public portal hostname.") from exc

    permitted = {
        domain.lower().strip(".")
        for domain in allowed_domains
    }

    if not any(
        hostname == domain or hostname.endswith("." + domain)
        for domain in permitted
    ):
        raise ValueError("Domain is not present in the allowed domain list.")

    return True


def fetch_html(url, allowed_domains, timeout=15, max_bytes=5000000):
    """Fetch HTML from an approved public portal."""

    validate_public_url(url, allowed_domains)

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=timeout,
        stream=True,
        allow_redirects=False
    )

    try:
        if response.status_code != 200:
            raise requests.HTTPError(
                f"Portal returned HTTP {response.status_code}"
            )

        content_type = response.headers.get(
            "Content-Type", ""
        ).lower()

        if "text/html" not in content_type:
            raise ValueError("Portal did not return HTML content.")

        content_length = response.headers.get("Content-Length")

        if content_length:
            try:
                if int(content_length) > max_bytes:
                    raise ValueError("Portal response exceeds size limit.")
            except ValueError as exc:
                if "size limit" in str(exc):
                    raise
                raise ValueError("Invalid response Content-Length.") from exc

        chunks = []
        total_size = 0

        for chunk in response.iter_content(chunk_size=65536):
            if not chunk:
                continue

            total_size += len(chunk)

            if total_size > max_bytes:
                raise ValueError("Portal response exceeds size limit.")

            chunks.append(chunk)

        return b"".join(chunks).decode(
            response.encoding or "utf-8",
            errors="replace"
        )

    finally:
        response.close()


def extract_html_tables(html):
    """Extract structural tables from HTML using BeautifulSoup."""

    if not isinstance(html, str) or not html.strip():
        raise ValueError("HTML content cannot be empty.")

    soup = BeautifulSoup(html, "html.parser")

    tables = soup.find_all("table")

    extracted_tables = []

    for table_index, table in enumerate(tables, start=1):

        rows = table.find_all("tr")

        if not rows:
            continue

        headers = []

        header_row = table.find("thead")

        if header_row:
            header_cells = header_row.find("tr")

            if header_cells:
                headers = [
                    cell.get_text(" ", strip=True)
                    for cell in header_cells.find_all(["th", "td"])
                ]

        if not headers:
            first_row = rows[0]

            if first_row.find_all("th"):
                headers = [
                    cell.get_text(" ", strip=True)
                    for cell in first_row.find_all(["th", "td"])
                ]

        if not headers:
            headers = [
                f"column_{index + 1}"
                for index, _ in enumerate(
                    rows[0].find_all(["td", "th"])
                )
            ]

        if not headers:
            continue

        headers = [
            header if header else f"column_{index + 1}"
            for index, header in enumerate(headers)
        ]

        records = []

        for row in rows:
            cells = row.find_all(["td", "th"], recursive=False)

            if not cells:
                continue

            values = [
                cell.get_text(" ", strip=True)
                for cell in cells
            ]

            if values == headers:
                continue

            # Handle different row widths safely.
            if len(values) < len(headers):
                values.extend(
                    [""] * (len(headers) - len(values))
                )

            elif len(values) > len(headers):
                headers.extend(
                    [
                        f"extra_column_{i + 1}"
                        for i in range(len(headers), len(values))
                    ]
                )

            records.append(values)

        if records:
            dataframe = pd.DataFrame(
                records,
                columns=headers
            )

            extracted_tables.append({
                "table_number": table_index,
                "columns": headers,
                "row_count": len(dataframe),
                "data": dataframe
            })

    return extracted_tables


def scrape_public_tables(
    urls,
    allowed_domains,
    timeout=15,
    max_bytes=5000000,
    max_tables=20
):
    """Fetch public portals and extract their structural tables."""

    results = []
    errors = []

    start_time = time.perf_counter()

    for url in urls:

        try:
            html = fetch_html(
                url,
                allowed_domains,
                timeout,
                max_bytes
            )

            tables = extract_html_tables(html)

            if len(tables) > max_tables:
                raise ValueError(
                    "Portal contains more tables than the configured limit."
                )

            for table in tables:
                results.append({
                    "source_url": url,
                    "table_number": table["table_number"],
                    "columns": table["columns"],
                    "row_count": table["row_count"],
                    "data": table["data"]
                })

        except (
            requests.RequestException,
            ValueError,
            TypeError,
            OSError
        ) as exc:

            errors.append({
                "source_url": url,
                "error": str(exc)
            })

    elapsed_time = time.perf_counter() - start_time

    return {
        "tables": results,
        "errors": errors,
        "total_tables": len(results),
        "total_scraped_rows": sum(
            item["row_count"] for item in results
        ),
        "scraping_time_seconds": round(elapsed_time, 4)
    }


def save_scraped_tables(results, output_directory):
    """Save extracted HTML tables as individual CSV files."""

    output_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    saved_files = []

    for index, table in enumerate(
        results["tables"],
        start=1
    ):

        filename = f"scraped_table_{index}.csv"

        output_path = output_directory / filename

        table["data"].to_csv(
            output_path,
            index=False
        )

        saved_files.append({
            "filename": filename,
            "source_url": table["source_url"],
            "rows": table["row_count"],
            "columns": table["columns"]
        })

    return saved_files
