"""直接看页面内容找链接"""
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
    "Accept-Language": "zh-CN,zh;q=0.9",
})

pages = [
    ("华中科技大学", "https://zsb.hust.edu.cn/"),
    ("浙江大学", "https://zdzsc.zju.edu.cn/"),
    ("武汉大学", "https://aoff.whu.edu.cn/"),
    ("清华大学", "https://www.join-tsinghua.edu.cn/"),
]

for name, url in pages:
    resp = session.get(url, timeout=15)
    soup = BeautifulSoup(resp.text, "html.parser")

    print(f"\n{'='*60}")
    print(f"  [{name}] — 页面所有链接 (前30)")
    print(f"{'='*60}")

    for a in soup.find_all("a", href=True)[:30]:
        href = a.get("href", "")
        text = a.get_text(strip=True)[:50]
        full = urljoin(url, href)
        print(f"  [{text:40s}] → {full[:100]}")
