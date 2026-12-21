
"""Safe extraction of structural tables from public web portals."""

import ipaddress
import time
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup


class ScraperError(ValueError):
    """Raised for invalid scraper input."""


def validate_url(url, allowed_domains):
    if not isinstance(url, str) or not url.strip():
        raise ScraperError("URL must be a non-empty string.")

    parsed = urlparse(url.strip())

    if parsed.scheme not in {"http", "https"}:
        raise ScraperError("Only HTTP and HTTPS URLs are supported.")

    if not parsed.hostname or parsed.username or parsed.password:
        raise ScraperError("Invalid URL or embedded credentials.")

    hostname = parsed.hostname.lower()

    try:
        ip = ipaddress.ip_address(hostname)
    except ValueError:
        ip = None

    if ip is not None:
        if not ip.is_global:
            raise ScraperError("Non-public IP addresses are not allowed.")

    domains = [
        str(domain).lower().strip(".")
        for domain in allowed_domains
        if isinstance(domain, str) and domain.strip()
    ]

    if not domains:
        raise ScraperError("Configure at least one allowed domain.")

    if not any(
        hostname == domain or hostname.endswith("." + domain)
        for domain in domains
    ):
        raise ScraperError(f"Domain is not allowlisted: {hostname}")

    return url.strip()


def _unique_headers(headers):
    result = []
    counts = {}

    for index, header in enumerate(headers):
        name = " ".join(header.split()).strip() or f"column_{index + 1}"
        counts[name] = counts.get(name, 0) + 1

        if counts[name] > 1:
            name = f"{name}_{counts[name]}"

        result.append(name)

    return result


def parse_html_tables(html, source_url, max_records=65000):
    """Extract table rows as dictionaries."""
    if not isinstance(html, str):
        raise ScraperError("HTML content must be text.")

    if not isinstance(max_records, int) or isinstance(max_records, bool):
        raise ScraperError("max_records must be an integer.")

    if max_records < 1:
        raise ScraperError("max_records must be positive.")

    soup = BeautifulSoup(html, "html.parser")
    records = []

    for table_index, table in enumerate(soup.find_all("table")):
        if len(records) >= max_records:
            break

        rows = table.find_all("tr")

        if not rows:
            continue

        thead = table.find("thead")
        header_row = (
            thead.find("tr")
            if thead and thead.find("tr")
            else rows[0]
        )

        header_cells = header_row.find_all(
            ["th", "td"],
            recursive=False,
        )

        if not header_cells:
            continue

        headers = _unique_headers([
            cell.get_text(" ", strip=True)
            for cell in header_cells
        ])

        tbody = table.find("tbody")

        if tbody:
            data_rows = tbody.find_all("tr")
        else:
            data_rows = [
                row for row in rows
                if row is not header_row
            ]

        for row_index, row in enumerate(data_rows):
            if len(records) >= max_records:
                break

            cells = row.find_all(
                ["th", "td"],
                recursive=False,
            )

            if not cells:
                continue

            values = [
                cell.get_text(" ", strip=True)
                for cell in cells
            ]

            if not any(values):
                continue

            if len(values) > len(headers):
                for index in range(len(headers), len(values)):
                    headers.append(f"extra_column_{index + 1}")

            values += [""] * (len(headers) - len(values))

            record = dict(zip(headers, values))
            record["source_url"] = source_url
            record["table_index"] = table_index
            record["row_index"] = row_index

            records.append(record)

    return records


def _robots_allowed(url, user_agent, session, timeout):
    """Check the portal's published robots.txt rules."""
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    try:
        response = session.get(
            robots_url,
            timeout=timeout,
            headers={"User-Agent": user_agent},
            allow_redirects=False,
        )

        if response.status_code == 404:
            return True

        response.raise_for_status()

        parser = RobotFileParser()
        parser.parse(response.text.splitlines())

        return parser.can_fetch(user_agent, url)

    except requests.RequestException:
        # Fail closed if the robots policy cannot be checked.
        return False


def scrape_public_tables(
    urls,
    allowed_domains,
    max_records=65000,
    timeout=15,
    delay=1,
    user_agent="PersonalFinanceResearchBot/1.0",
    respect_robots=True,
    session=None,
):
    """Scrape configured public pages and return records, errors and duration."""

    if not isinstance(urls, list):
        raise ScraperError("urls must be a list.")

    if not isinstance(max_records, int) or isinstance(max_records, bool):
        raise ScraperError("max_records must be an integer.")

    if max_records < 1:
        raise ScraperError("max_records must be positive.")

    if timeout <= 0 or delay < 0:
        raise ScraperError("Invalid timeout or delay.")

    if not isinstance(user_agent, str) or not user_agent.strip():
        raise ScraperError("A user-agent string is required.")

    checked_urls = [
        validate_url(url, allowed_domains)
        for url in urls
    ]

    http = session or requests.Session()
    records = []
    errors = []
    start = time.perf_counter()

    try:
        for url_index, url in enumerate(checked_urls):
            if len(records) >= max_records:
                break

            if url_index > 0 and delay:
                time.sleep(delay)

            try:
                if respect_robots and not _robots_allowed(
                    url, user_agent, http, timeout
                ):
                    errors.append({
                        "url": url,
                        "error": "Robots policy disallows access or could not be checked.",
                    })
                    continue

                response = http.get(
                    url,
                    timeout=timeout,
                    headers={"User-Agent": user_agent},
                    allow_redirects=False,
                )

                if 300 <= response.status_code < 400:
                    errors.append({
                        "url": url,
                        "error": "Redirect refused. Add the approved destination URL explicitly.",
                    })
                    continue

                response.raise_for_status()

                page_records = parse_html_tables(
                    response.text,
                    source_url=url,
                    max_records=max_records - len(records),
                )

                records.extend(page_records)

            except requests.RequestException as exc:
                errors.append({
                    "url": url,
                    "error": str(exc),
                })

            except ScraperError as exc:
                errors.append({
                    "url": url,
                    "error": str(exc),
                })

    finally:
        if session is None:
            http.close()

    elapsed = time.perf_counter() - start

    return records, errors, round(elapsed, 4)
