import json


def write_json_report(page_data, filename="report.json"):
    # 1. Filter out any potential None values and sort by 'url'
    pages = sorted(
        [p for p in page_data.values() if p is not None],
        key=lambda p: p["url"],
    )

    # 2. Write formatted JSON to file
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(pages, f, indent=2)