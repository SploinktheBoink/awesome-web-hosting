"""Build the directory's addition dates from the main branch README history."""
import json
import re
import subprocess
from pathlib import Path

from validate_readme import ROW

history = subprocess.check_output(
    ["git", "log", "--first-parent", "-p", "--format=@%cs", "--", "README.md"],
    text=True,
)
# Walk backwards, keeping the earliest appearance across edits and URL changes.
names, urls = {}, {}
for line in history.splitlines():
    if line.startswith("@20"):
        date = line[1:]
    row = re.match(r"^\+\|(?:\s*\d+\s*\|)?\s*\[([^\]]+)\]\((https?://[^)]+)\)\s*\|", line)
    if row:
        name, url = row.groups()
        names[name.casefold()] = urls[url.rstrip("/")] = date

dates = {}
for line in Path("README.md").read_text().splitlines():
    row = ROW.match(line)
    if row:
        name, url = row.group(1, 2)
        dates[url] = min(names[name.casefold()], urls[url.rstrip("/")])
Path("assets/added.json").write_text(json.dumps(dates, indent=2, sort_keys=True) + "\n")
