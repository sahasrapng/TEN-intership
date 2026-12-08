import time
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
import requests
from parser import extract_tables

def check_robots_permission(url, user_agent, timeout=15):
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    response = requests.get(
        robots_url,
        headers={"User-Agent": user_agent},
        timeout=timeout
    )

    if response.status_code == 404:
        return True

    response.raise_for_status()
    parser = RobotFileParser()
    parser.set_url(robots_url)
    parser.parse(response.text.splitlines())
    return parser.can_fetch(user_agent, url)
def fetch_page(url, user_agent, timeout=15):
    if not check_robots_permission(url, user_agent, timeout):
        raise PermissionError(
            f"Robots.txt does not permit scraping: {url}"
        )

    response = requests.get(
        url,
        headers={"User-Agent": user_agent},
        timeout=timeout
    )

    response.raise_for_status()
    return response.text
def scrape_urls(urls, settings):
    all_records = []
    for url in urls:
        if len(all_records) >= settings["max_records"]:
            break
        html = fetch_page(
            url,
            settings["user_agent"],
            settings["timeout"]
        )
        records = extract_tables(html)
        for record in records:
            record["source_url"] = url
            all_records.append(record)
            if len(all_records) >= settings["max_records"]:
                break
        if len(all_records) < settings["max_records"]:
            time.sleep(settings["request_delay"])

    return all_records
