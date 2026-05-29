"""ตรวจสอบ Pantip search page structure"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
from bs4 import BeautifulSoup

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0",
    "Accept-Language": "th-TH,th;q=0.9",
}

# search หา "เรื่องผี" บน Pantip
url = "https://pantip.com/search?q=%E0%B9%80%E0%B8%A3%E0%B8%B7%E0%B9%88%E0%B8%AD%E0%B8%87%E0%B8%9C%E0%B8%B5&type=topic"
r = requests.get(url, headers=headers, timeout=10)

soup = BeautifulSoup(r.text, "lxml")

# หา topic links
links = [a["href"] for a in soup.find_all("a", href=True) if "/topic/" in a["href"]]
print(f"Topic links: {len(links)}")
for l in links[:8]:
    print(f"  {l}")

# ดู __NEXT_DATA__
import json
next_data = soup.find("script", id="__NEXT_DATA__")
if next_data:
    print("\n__NEXT_DATA__ มีอยู่!")
    data = json.loads(next_data.string)
    print("Top-level keys:", list(data.keys()))
else:
    print("\nไม่มี __NEXT_DATA__")
