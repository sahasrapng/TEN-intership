
"""Student Attendance Portal - Public HTML Table Scraper."""

import ipaddress
import socket
import time
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
import requests
from bs4 import BeautifulSoup


USER_AGENT = (
    "StudentAttendancePortal/1.0 "
    "(Educational public data extraction)"
)


def validate_public_url(url, allowed_domains):
    """Validate HTTPS URLs and restrict access to approved public domains."""

    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL cannot be empty.")

    if not isinstance(allowed_domains, list) or not allowed_domains:
        raise ValueError("An approved domain allowlist is required.")

    parsed = urlparse(url.strip())

    if parsed.scheme.lower() != "https":
        raise ValueError("Only HTTPS URLs are allowed.")

    if not parsed.hostname:
        raise ValueError("Invalid URL: hostname is missing.")

    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not allowed.")

    hostname = parsed.hostname.lower().rstrip(".")

    if hostname == "localhost" or hostname.endswith(".localhost"):
        raise ValueError("Localhost addresses are not allowed.")

    try:
        addresses = socket.getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM
        )

        if not addresses:
            raise ValueError("Hostname did not resolve to an IP address.")

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                raise ValueError(
                    "Private or non-public IP addresses are not allowed."
                )

    except socket.gaierror as exc:
        raise ValueError(
            "Unable to resolve public portal hostname."
        ) from exc

    permitted_domains = {
        domain.strip().lower().rstrip(".")
        for domain in allowed_domains
        if isinstance(domain, str) and domain.strip()
    }

    if not permitted_domains:
        raise ValueError("No valid approved domains configured.")

    if not any(
        hostname == domain or hostname.endswith("." + domain)
        for domain in permitted_domains
    ):
        raise ValueError(
            f"Domain '{hostname}' is not approved."
        )

    return True


def fetch_html(
    url,
    allowed_domains,
    timeout=15,
    max_bytes=5000000
):
    """Fetch HTML from an approved public portal."""

    if (
        isinstance(timeout, bool)
        or not isinstance(timeout, (int, float))
        or timeout <= 0
    ):
        raise ValueError("Timeout must be a positive number.")

    if (
        isinstance(max_bytes, bool)
        or not isinstance(max_bytes, int)
        or max_bytes <= 0
    ):
        raise ValueError("Maximum response size must be positive.")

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
                f"HTTP error: status code {response.status_code}"
            )

        content_type = response.headers.get(
            "Content-Type",
            ""
        ).lower()

        if "text/html" not in content_type:
            raise ValueError(
                "The public portal did not return HTML content."
            )

        content_length = response.headers.get("Content-Length")

        if content_length:
            try:
                declared_size = int(content_length)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    "Invalid Content-Length header."
                ) from exc

            if declared_size < 0 or declared_size > max_bytes:
                raise ValueError(
                    "Response exceeds the configured size limit."
                )

        chunks = []
        total_size = 0

        for chunk in response.iter_content(
            chunk_size=65536
        ):
            if not chunk:
                continue

            total_size += len(chunk)

            if total_size > max_bytes:
                raise ValueError(
                    "Downloaded response exceeds maximum size."
                )

            chunks.append(chunk)

        encoding = response.encoding or "utf-8"

        return b"".join(chunks).decode(
            encoding,
            errors="replace"
        )

    finally:
        response.close()


def extract_html_tables(html):
    """Extract and normalize structural HTML tables."""

    if not isinstance(html, str) or not html.strip():
        raise ValueError("HTML content cannot be empty.")

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    html_tables = soup.find_all("table")

    extracted_tables = []

    for table_index, table in enumerate(
        html_tables,
        start=1
    ):

        rows = table.find_all("tr")

        if not rows:
            continue

        # Extract headers from the table's thead section.
        header_section = table.find("thead")

        if header_section:
            header_row = header_section.find("tr")

            header_cells = (
                header_row.find_all(
                    ["th", "td"],
                    recursive=False
                )
                if header_row else []
            )
        else:
            header_cells = []

        # Fall back to the first row containing header cells.
        if not header_cells:
            first_header_row = next(
                (
                    row for row in rows
                    if row.find_all("th", recursive=False)
                ),
                None
            )

            if first_header_row:
                header_cells = first_header_row.find_all(
                    ["th", "td"],
                    recursive=False
                )

        headers = [
            cell.get_text(" ", strip=True)
            for cell in header_cells
        ]

        data_rows = []

        for row in rows:

            cells = row.find_all(
                ["td", "th"],
                recursive=False
            )

            if not cells:
                continue

            values = [
                cell.get_text(" ", strip=True)
                for cell in cells
            ]

            # Skip the identified header row.
            if header_cells and all(
                cell is header_cell
                for cell, header_cell in zip(cells, header_cells)
            ) and len(cells) == len(header_cells):
                continue

            if not headers and row.find_all("th", recursive=False):
                headers = values
                continue

            data_rows.append(values)

        if not data_rows:
            continue

        # Generate column names when the portal has no headers.
        if not headers:
            max_width = max(
                len(row) for row in data_rows
            )

            headers = [
                f"column_{index + 1}"
                for index in range(max_width)
            ]

        # Handle rows containing additional or missing cells.
        max_width = max(
            len(headers),
            max(len(row) for row in data_rows)
        )

        headers.extend(
            [
                f"extra_column_{index + 1}"
                for index in range(len(headers), max_width)
            ]
        )

        normalized_rows = [
            row + [""] * (max_width - len(row))
            for row in data_rows
        ]

        dataframe = pd.DataFrame(
            normalized_rows,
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
    """Scrape configured public webpages and extract their tables."""

    if not isinstance(urls, list):
        raise TypeError("URLs must be provided as a list.")

    if not isinstance(allowed_domains, list):
        raise TypeError("Allowed domains must be provided as a list.")

    if (
        isinstance(max_tables, bool)
        or not isinstance(max_tables, int)
        or max_tables <= 0
    ):
        raise ValueError("Maximum tables must be a positive integer.")

    results = []
    errors = []

    start_time = time.perf_counter()

    for url in urls:

        try:
            html = fetch_html(
                url=url,
                allowed_domains=allowed_domains,
                timeout=timeout,
                max_bytes=max_bytes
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

    total_rows = sum(
        table["row_count"]
        for table in results
    )

    return {
        "tables": results,
        "errors": errors,
        "total_tables": len(results),
        "total_scraped_rows": total_rows,
        "scraping_time_seconds": round(
            elapsed_time,
            4
        )
    }


def save_scraped_tables(results, output_directory):
    """Save extracted tables as individual CSV files."""

    if not isinstance(results, dict):
        raise TypeError("Scraping results must be a dictionary.")

    if "tables" not in results:
        raise ValueError("Scraping results do not contain tables.")

    if not isinstance(results["tables"], list):
        raise ValueError("Tables must be provided as a list.")

    output_directory = Path(output_directory).resolve()

    output_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    saved_files = []

    for index, table in enumerate(
        results["tables"],
        start=1
    ):

        dataframe = table.get("data")

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError(
                "Each scraped table must contain a pandas DataFrame."
            )

        filename = f"scraped_table_{index}.csv"

        output_path = output_directory / filename

        dataframe.to_csv(
            output_path,
            index=False
        )

        saved_files.append({
            "filename": filename,
            "source_url": table.get("source_url", ""),
            "rows": len(dataframe),
            "columns": list(dataframe.columns)
        })

    return saved_files
