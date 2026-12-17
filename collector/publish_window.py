"""Enforce the annual December publishing window using UTC calendar dates."""
import os
from datetime import datetime, timezone


def publication_window(now: datetime, requested_year: str = "") -> dict[str, str]:
    utc = now.astimezone(timezone.utc)
    if utc.month != 12:
        return {"publish": "false"}
    year = str(utc.year)
    if requested_year and requested_year != year:
        raise ValueError("Only the current UTC year can be published")
    return {"publish": "true", "year": year, "day": utc.date().isoformat()}


if __name__ == "__main__":
    result = publication_window(
        datetime.now(timezone.utc), os.environ.get("REQUESTED_YEAR", "")
    )
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        for key, value in result.items():
            print(f"{key}={value}", file=output)
    if result["publish"] == "false":
        print("Outside December UTC: retaining the latest published Yearbook.")
