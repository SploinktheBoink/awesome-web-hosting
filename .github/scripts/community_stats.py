"""Cache repository counts with the weekly contributor wall refresh."""
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

path = Path("assets/community.json")
previous = json.loads(path.read_text())
today = datetime.now(timezone.utc).date().isoformat()
stats = {
    "stars": len(Path("stars.tsv").read_text().splitlines()),
    "contributors": len(Path("contributors.txt").read_text().splitlines()),
    "checked": today,
}

# Read the same counter as the README without embedding its SVG on the site.
badge = re.search(r"!\[Visits\]\((https://api\.visitorbadge\.io/[^)]+)\)", Path("README.md").read_text())
try:
    request = Request(badge[1], headers={"User-Agent": "Mozilla/5.0 Awesome-Web-Hosting"})
    with urlopen(request, timeout=15) as response:
        label = re.search(rb'aria-label="visits: ([0-9,]+)"', response.read(), re.I)
    if not label:
        raise ValueError("Visit count unavailable")
    stats["visits"] = int(label[1].replace(b",", b""))
except (OSError, ValueError, TypeError) as error:
    print(f"Keeping last visit count: {error}")
    stats["visits"] = previous["visits"]
    stats["visitsChecked"] = previous.get("visitsChecked", previous["checked"])

path.write_text(json.dumps(stats, indent=2) + "\n")
