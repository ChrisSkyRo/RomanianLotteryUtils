"""Fetching and parsing the loto49.ro archive."""
import re

ARCHIVE_URL = "https://www.loto49.ro/arhiva-loto49.php"
USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
DATE_RE = re.compile(r"<td[^>]*>(\d{4})-(\d{2})-(\d{1,2})</td>")
NUMBER_RE = re.compile(r"<td[^>]*>(\d{1,2})</td>")


def parse_draws(html):
    """Return [(YYYY-MM-DD, (n1..n6)), ...] in page order."""
    draws = []
    for match in DATE_RE.finditer(html):
        year, month, day = match.groups()
        section = html[match.end():match.end() + 500]
        numbers = tuple(int(n) for n in NUMBER_RE.findall(section)[:6])
        if len(numbers) == 6 and all(1 <= n <= 49 for n in numbers):
            draws.append((f"{year}-{month}-{int(day):02d}", numbers))
    return draws
