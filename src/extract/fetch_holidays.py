"""Extract Thai public holidays for the analysis window and save them as raw JSON.

Source: the open source `holidays` Python package (MIT license),
https://github.com/vacanza/holidays, which encodes the official Thai holiday
calendar including Buddhist lunar holidays and substitution days.

Run from the repository root:
    python -m src.extract.fetch_holidays
"""
import json
from datetime import date

import holidays

from src.config import END_YEAR, HOLIDAYS_DIR, START_YEAR


def fetch_thai_holidays(start_year: int = START_YEAR, end_year: int = END_YEAR) -> list[dict]:
    th = holidays.country_holidays("TH", years=range(start_year, end_year + 1), language="en_US")
    return [
        {"date": d.isoformat(), "name": name, "country_code": "TH"}
        for d, name in sorted(th.items())
    ]


def main() -> None:
    HOLIDAYS_DIR.mkdir(parents=True, exist_ok=True)
    records = fetch_thai_holidays()
    out = HOLIDAYS_DIR / f"{START_YEAR}_{END_YEAR}_thai_public_holidays.json"
    payload = {
        "source": "python holidays package",
        "source_url": "https://github.com/vacanza/holidays",
        "package_version": holidays.__version__,
        "license": "MIT",
        "extracted_on": date.today().isoformat(),
        "records": records,
    }
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(records)} holidays to {out.relative_to(HOLIDAYS_DIR.parents[2])}")


if __name__ == "__main__":
    main()
