"""Проверка содержимого публичной папки без доступа к сети."""
from html.parser import HTMLParser
from pathlib import Path
import re
import xml.etree.ElementTree as ET

root = Path("docs")
expected = {"index.html", "style.css", "training.jpg", "mark.svg",
            "Manrope.ttf", "OFL.txt", "credits.txt", ".nojekyll"}
if (root / "CNAME").exists():
    expected.add("CNAME")
    assert (root / "CNAME").read_text().strip() == "fitoplatform.com"
assert {p.name for p in root.iterdir()} == expected
for p in root.iterdir():
    assert p.is_file() and not p.is_symlink()
    assert p.name == ".nojekyll" or p.stat().st_size > 0

links, ids = set(), set()
canonical, metadata = [], {}
home = "https://fitoplatform.com/"
class Page(HTMLParser):
    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        assert tag not in ("script", "form", "iframe")
        if "id" in values:
            assert values["id"] not in ids
            ids.add(values["id"])
        if tag == "link" and values.get("rel") == "canonical":
            canonical.append(values["href"])
            return
        if tag == "meta" and "property" in values:
            metadata[values["property"]] = values["content"]
        for attr in ("href", "src"):
            if attr in values:
                links.add(values[attr])

page = Page()
page.feed((root / "index.html").read_text())
page.close()
assert canonical == [home]
assert metadata["og:url"] == home
assert metadata["og:image"] == home + "training.jpg"
assert metadata["og:title"] and metadata["og:description"]
base = "https://app.fitoplatform.com/"
account = base + "account.html?next=./#"
external = {base, account + "signin-form", account + "signup-form"}
assert external <= links
for link in links - external:
    assert link in expected | {"./", "#"} or link.removeprefix("#") in ids, link
assert re.findall(r"url\(([^)]*)\)", (root / "style.css").read_text()) == ["Manrope.ttf"]
ET.parse(root / "mark.svg")
