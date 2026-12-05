
import requests
import pandas as pd
import json
import time
from bs4 import BeautifulSoup
from pathlib import Path


# Load external settings
with open("config.json", "r") as file:
    config = json.load(file)


def validate_url(url):
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL cannot be empty")

    if not url.startswith(("http://", "https://")):
        raise ValueError("Invalid URL")

    return True


def fetch_html(url):
    validate_url(url)

    for attempt in range(config["max_retries"]):
        try:
            response = requests.get(
                url,
                timeout=config["timeout"],
                headers={"User-Agent": config["user_agent"]}
            )

            response.raise_for_status()
            return response.text

        except requests.RequestException:
            if attempt == config["max_retries"] - 1:
                raise

            time.sleep(1)


def extract_tables(html):
    if not isinstance(html, str) or not html.strip():
        raise ValueError("HTML content cannot be empty")

    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table")

    extracted_data = []

    for table in tables:
        rows = table.find_all("tr")

        if not rows:
            continue

        headers = [
            cell.get_text(strip=True)
            for cell in rows[0].find_all(["th", "td"])
        ]

        if not headers:
            continue

        records = []

        for row in rows[1:]:
            values = [
                cell.get_text(" ", strip=True)
                for cell in row.find_all(["td", "th"])
            ]

            if len(values) == len(headers):
                records.append(values)

        if records:
            dataframe = pd.DataFrame(records, columns=headers)
            extracted_data.append(dataframe)

    return extracted_data


def scrape_hospital_data(url):
    html = fetch_html(url)
    tables = extract_tables(html)

    if not tables:
        raise ValueError("No structural tables found")

    return tables


if __name__ == "__main__":
    print("Hospital Appointment Scraper is ready!")
