import ipaddress
import socket
import time
from urllib.parse import urlparse

import pandas as pd
import requests
from bs4 import BeautifulSoup


def validate_url(url, allowed_hosts):
    """Allow only configured public HTTP/HTTPS hosts."""

    parsed = urlparse(url)

    if parsed.scheme != "https":
        raise ValueError("Only HTTPS URLs are permitted.")

    if not parsed.hostname:
        raise ValueError("Invalid URL.")

    host = parsed.hostname.lower()

    if host not in allowed_hosts:
        raise ValueError("Host is not in the configured allowlist.")

    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not allowed.")

    try:
        addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    except socket.gaierror as error:
        raise ValueError("Unable to resolve target host.") from error

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])

        if not ip.is_global:
            raise ValueError("Non-public IP addresses are not permitted.")

    return True


def fetch_html(url, allowed_hosts, timeout=15, max_bytes=5000000):
    """Fetch HTML safely from an approved public portal."""

    validate_url(url, allowed_hosts)

    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("Timeout must be positive.")

    if not isinstance(max_bytes, int) or max_bytes <= 0:
        raise ValueError("Maximum response size must be positive.")

    response = requests.get(
        url,
        timeout=timeout,
        headers={"User-Agent": "FoodDeliveryTracker/1.0"},
        stream=True,
        allow_redirects=False
    )

    response.raise_for_status()

    if 300 <= response.status_code < 400:
        raise ValueError("Redirects are not permitted.")

    content_type = response.headers.get("Content-Type", "").lower()

    if "text/html" not in content_type:
        raise ValueError("Target did not return HTML.")

    content = bytearray()

    for chunk in response.iter_content(chunk_size=65536):
        content.extend(chunk)

        if len(content) > max_bytes:
            raise ValueError("HTML response exceeds size limit.")

    return bytes(content)


def normalize_column_name(name):
    """Convert column headings into consistent names."""

    import re

    name = str(name).strip().lower()
    name = re.sub(r"[^a-z0-9]+", "_", name)
    return name.strip("_") or "unnamed_column"


def extract_tables(html, source_url="local"):
    """Extract structural tables from HTML."""

    soup = BeautifulSoup(html, "lxml")
    records = []

    tables = soup.find_all("table")

    for table_index, table in enumerate(tables):
        rows = table.find_all("tr")

        if not rows:
            continue

        first_row = rows[0]

        headers = [
            normalize_column_name(cell.get_text(" ", strip=True))
            for cell in first_row.find_all(["th", "td"])
        ]

        if not headers:
            continue

        if first_row.find_all("th"):
            data_rows = rows[1:]
        else:
            data_rows = rows[1:]

        for row_index, row in enumerate(data_rows):
            cells = row.find_all(["td", "th"])

            if not cells:
                continue

            values = [
                cell.get_text(" ", strip=True)
                for cell in cells
            ]

            if not any(values):
                continue

            # Align inconsistent row lengths.
            values = values[:len(headers)]
            values.extend([""] * (len(headers) - len(values)))

            record = dict(zip(headers, values))

            record["source_url"] = source_url
            record["table_index"] = table_index
            record["source_row"] = row_index

            records.append(record)

    return pd.DataFrame(records)


def scrape_portals(
    urls,
    allowed_hosts,
    max_records=25000,
    timeout=15,
    max_bytes=5000000
):
    """Scrape tables from multiple approved portals."""

    if not isinstance(max_records, int) or isinstance(max_records, bool):
        raise ValueError("Maximum records must be an integer.")

    if max_records <= 0:
        raise ValueError("Maximum records must be positive.")

    start = time.perf_counter()

    all_frames = []
    errors = []

    for url in urls:
        if sum(len(frame) for frame in all_frames) >= max_records:
            break

        try:
            html = fetch_html(
                url,
                allowed_hosts,
                timeout=timeout,
                max_bytes=max_bytes
            )

            remaining = max_records - sum(
                len(frame) for frame in all_frames
            )

            frame = extract_tables(html, source_url=url)

            if not frame.empty:
                all_frames.append(frame.head(remaining))

        except (requests.RequestException, ValueError) as error:
            errors.append({
                "url": url,
                "error": str(error)
            })

    if all_frames:
        result = pd.concat(
            all_frames,
            ignore_index=True,
            sort=False
        )

        result = result.head(max_records)
        result = result.drop_duplicates().reset_index(drop=True)

    else:
        result = pd.DataFrame()

    elapsed = time.perf_counter() - start

    report = {
        "urls_attempted": len(urls),
        "successful_tables_records": len(result),
        "errors": errors,
        "scraping_time_seconds": round(elapsed, 4),
        "records_per_second": round(
            len(result) / elapsed, 2
        ) if elapsed > 0 else None
    }

    return result, report
