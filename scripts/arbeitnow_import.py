#!/usr/bin/env python3
"""Normalize an authorized, already-local Arbeitnow response. No network I/O."""
import argparse
import json
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

from jobs import UNKNOWN, normalize_url
from storage import Invalid, read


class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden = set()
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden.add(tag)

    def handle_endtag(self, tag):
        self.hidden.discard(tag)

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def normalize(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise Invalid("Expected an Arbeitnow data array")
    result, urls = [], set()
    for row in payload["data"]:
        if not isinstance(row, dict):
            continue
        def string(key):
            value = row.get(key)
            return value.strip() if isinstance(value, str) else ""

        company, title, raw_url = string("company_name"), string("title"), string("url")
        if not company or not title or not raw_url.startswith("https://"):
            continue
        try:
            url = normalize_url(raw_url)
        except (ValueError, UnicodeError):
            continue
        if url in urls:
            continue
        urls.add(url)
        content = Text()
        content.feed(string("description"))
        content.close()
        description = " ".join(" ".join(content.parts).split())
        timestamp = row.get("created_at")
        posting_date = UNKNOWN
        if type(timestamp) is int:
            try:
                posting_date = datetime.fromtimestamp(timestamp, timezone.utc).date().isoformat()
            except (ValueError, OverflowError, OSError):
                pass
        result.append({
            "company": company, "position": title, "location": string("location") or UNKNOWN,
            "original_url": raw_url, "application_url": UNKNOWN, "source": "Arbeitnow",
            "posting_date": posting_date, "verification": "unverified", "description": description,
        })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(normalize(json.loads(read(args.input))), ensure_ascii=False, indent=2))
    except (OSError, ValueError):
        print("Unable to normalize the local JSON response", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
