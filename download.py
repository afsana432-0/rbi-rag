"""Save RBI Master Directions as text files in docs/. Skips files you already have."""
import pathlib
import re
import time

import requests
from bs4 import BeautifulSoup

URL = "https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id={}"
IDS = [13141, 13155, 13163, 13642, 13641, 13643, 13139, 13271, 13806, 13807,
       13808, 13760, 13751, 13502, 13374, 12898, 12896, 12616, 12156]


def to_text(html):
    page = BeautifulSoup(re.sub(r"\s+", " ", html), "html.parser")
    title = page.find_all(class_="tableheader")[1].get_text(" ", strip=True)
    body = page.find(class_="tablecontent2")
    for tag in body.find_all(["p", "tr", "li", "br"]):
        tag.insert_before("\n")
    for cell in body.find_all("td"):
        cell.append(" | ")
    lines = [re.sub(r"\s+", " ", line).strip(" |") for line in body.get_text(" ").split("\n")]
    return "\n".join([title] + [line for line in lines if line])


if __name__ == "__main__":
    for i in IDS:
        path = pathlib.Path("docs", f"{i}.txt")
        if path.exists():
            continue
        r = requests.get(URL.format(i), timeout=60, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()  # 418 means RBI is limiting you: wait and run again later
        path.parent.mkdir(exist_ok=True)
        path.write_text(to_text(r.text), encoding="utf-8")
        print("saved", path)
        time.sleep(10)
