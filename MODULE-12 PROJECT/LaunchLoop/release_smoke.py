"""Run post-deployment smoke checks against a LaunchLoop frontend and API."""
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://127.0.0.1:5173").rstrip("/")
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/api").rstrip("/")
API_ROOT = os.getenv("API_ROOT", API_URL[:-4] if API_URL.endswith("/api") else API_URL)


def check(url: str, expected: int = 200) -> None:
    try:
        with urlopen(Request(url, headers={"User-Agent": "launchloop-release-smoke/1.0"}), timeout=15) as response:
            if response.status != expected:
                raise RuntimeError(f"{url} returned {response.status}, expected {expected}")
            print(f"PASS {response.status} {url}")
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(f"Could not reach {url}: {exc}") from exc


def main() -> int:
    try:
        check(f"{API_URL}/health")
        check(f"{API_ROOT}/docs")
        for path in ("/", "/courses", "/projects", "/mentors", "/internships", "/login"):
            check(f"{FRONTEND_URL}{path}")
    except RuntimeError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1
    print("LaunchLoop release smoke checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
