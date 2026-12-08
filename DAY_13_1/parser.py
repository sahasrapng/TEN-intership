from bs4 import BeautifulSoup
def extract_tables(html):
    if not isinstance(html, str) or not html.strip():
        raise ValueError("HTML content cannot be empty.")

    soup = BeautifulSoup(html, "html.parser")

    extracted = []

    for table in soup.find_all("table"):
        headers = []

        header_row = table.find("tr")

        if header_row:
            headers = [
                cell.get_text(" ", strip=True)
                for cell in header_row.find_all(["th", "td"])
            ]

        if not headers:
            continue

        rows = []

        for row in table.find_all("tr")[1:]:
            cells = [
                cell.get_text(" ", strip=True)
                for cell in row.find_all(["td", "th"])
            ]

            if cells and len(cells) == len(headers):
                rows.append(dict(zip(headers, cells)))

        if rows:
            extracted.extend(rows)

    return extracted
