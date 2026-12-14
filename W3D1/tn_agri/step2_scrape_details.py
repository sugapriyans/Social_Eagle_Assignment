import json
import time
import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0"}

# Labels exactly as they appear on each scheme page (spelling copied from the site, e.g. "Sponsered")
FIELD_LABELS = {
    "Concerned Department:": "department",
    "Concerned District:": "district",
    "Organisation Name:": "organisation",
    "Scheme Title/Name:": "title",
    "Associated Scheme:": "associated_scheme",
    "Sponsered By:": "sponsored_by",
    "Funding Pattern:": "funding_pattern",
    "Beneficiaries:": "beneficiaries",
    "Types of Benefits:": "benefit_type",
    "Income:": "income",
    "Age From:": "age_from",
    "Age To:": "age_to",
    "Community:": "community",
    "How To avail:": "how_to_avail",
    "Introduced On:": "introduced_on",
    "Description:": "description",
    "Scheme Type:": "scheme_type",
    "Uploaded File:": "uploaded_file",
}
# Section headings with no value of their own; they only mark where a field ends
STOP_LABELS = ["Scheme Details:", "Eligibility criteria:", "Validity of the Scheme:",
               "Content owned and Maintained by"]


def parse_scheme_page(html: str) -> dict:
    """Read one scheme page and return its fields as a flat dict."""
    soup = BeautifulSoup(html, "html.parser")
    lines = [ln.strip() for ln in soup.get_text("\n").split("\n") if ln.strip()]
    all_labels = list(FIELD_LABELS) + STOP_LABELS

    data = {key: "" for key in FIELD_LABELS.values()}
    current_key = None
    for line in lines:
        label = next((lb for lb in all_labels if line.startswith(lb)), None)
        if label:                                   # a new label starts here
            current_key = FIELD_LABELS.get(label)   # None for section headings
            if current_key:
                rest = line[len(label):].strip()    # value on the same line, if any
                if rest:
                    data[current_key] = rest
            if label.startswith("Content owned"):  # page footer: stop reading
                break
        elif current_key:                           # value on the following line(s)
            data[current_key] = (data[current_key] + " " + line).strip()

    if data["uploaded_file"] == "-":
        data["uploaded_file"] = ""
    return data


def scrape_details(scheme_links: list[dict]) -> list[dict]:
    schemes = []
    for i, item in enumerate(scheme_links, 1):
        for attempt in range(3):                    # retry up to 3 times (govt site can be slow)
            try:
                resp = requests.get(item["url"], headers=HEADERS, timeout=30)
                resp.raise_for_status()
                break
            except requests.RequestException as e:
                print(f"   retry {attempt + 1} for {item['name']}: {e}")
                time.sleep(3)
        else:
            print(f"[{i}] FAILED: {item['name']}")
            continue

        details = parse_scheme_page(resp.text)
        details["name"] = item["name"]
        details["url"] = item["url"]
        schemes.append(details)
        print(f"[{i}/{len(scheme_links)}] {item['name']}")
        time.sleep(1)                               # 1 second between pages, to be polite
    return schemes


if __name__ == "__main__":
    with open("scheme_links.json", encoding="utf-8") as f:
        scheme_links = json.load(f)

    schemes = scrape_details(scheme_links)

    with open("schemes.json", "w", encoding="utf-8") as f:
        json.dump(schemes, f, indent=2, ensure_ascii=False)
    print(f"\nSaved {len(schemes)} schemes to schemes.json")

    # Show one example to check the fields
    sample = next((s for s in schemes if "Gypsum - Oil" in s["name"]), schemes[0])
    print("\nSample:")
    print(json.dumps(sample, indent=2, ensure_ascii=False))