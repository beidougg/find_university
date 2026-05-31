"""深入探测各数据源"""
import requests
import re
import json

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
                  "Accept": "application/json, text/plain, */*"})

print("=" * 60)
print("1. 教育部高校名单 - 深挖")
print("=" * 60)
resp = requests.get("https://hudong.moe.gov.cn/qggxmd/", timeout=15)
html = resp.text
# 看看有没有 JSON/JS 数据
json_patterns = [
    r'data\s*:\s*(\[.*?\])',
    r'list\s*:\s*(\[.*?\])',
    r'items\s*:\s*(\[.*?\])',
]
for p in json_patterns:
    m = re.search(p, html, re.DOTALL)
    if m:
        print(f"  Found: {p[:30]}... len={len(m.group(1))}")
        print(f"  Preview: {m.group(1)[:500]}")
        break
else:
    # 打印 table 周围
    idx = html.find('<table')
    if idx > 0:
        print(f"  Table at pos {idx}:")
        print(html[idx:idx+1500])

print()
print("=" * 60)
print("2. 软科排名 API - 深挖")
print("=" * 60)
for url in [
    "https://www.shanghairanking.cn/api/pub/v1/bcur?year=2025&type=all",
    "https://www.shanghairanking.cn/api/pub/v1/bcur?year=2025&page=1&size=100",
]:
    try:
        resp = s.get(url, timeout=10)
        print(f"  {url}")
        print(f"    Status: {resp.status_code}")
        data = resp.json()
        print(f"    Response: {json.dumps(data, ensure_ascii=False)[:1000]}")
        if 'data' in data and data['data']:
            print(f"    Data keys: {list(data['data'].keys()) if isinstance(data['data'], dict) else 'list'}")
            if isinstance(data['data'], dict) and 'items' in data['data']:
                items = data['data']['items']
                print(f"    Items count: {len(items)}")
                if items:
                    print(f"    First item: {json.dumps(items[0], ensure_ascii=False)[:500]}")
        break
    except Exception as e:
        print(f"    ERROR: {e}")

print()
print("=" * 60)
print("3. 软科排名 HTML - 找数据")
print("=" * 60)
resp = s.get("https://www.shanghairanking.cn/rankings/bcur/2025", timeout=15)
html = resp.text
# 找 script 中的 JSON 数据
scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
for i, script in enumerate(scripts):
    if len(script) > 1000 and ('ranking' in script.lower() or 'university' in script.lower() or 'list' in script.lower()[:200]):
        print(f"  Script[{i}]: len={len(script)}")
        print(f"  First 500: {script[:500]}")
        break
else:
    # 找页面中的文本数据
    text = re.sub(r'<[^>]+>', '\n', html)
    lines = [l.strip() for l in text.split('\n') if l.strip() and len(l.strip()) > 3]
    print(f"  Cleaned text lines: {len(lines)}")
    for l in lines[:30]:
        print(f"    {l[:120]}")

print()
print("=" * 60)
print("4. 教育部门户 - 其他路径")
print("=" * 60)
for url in [
    "https://www.moe.gov.cn/jyb_xxgk/s5743/s5744/A08/",
    "https://www.moe.gov.cn/jyb_xxgk/moe_1034/",
]:
    try:
        resp = s.get(url, timeout=10)
        print(f"  {url} => {resp.status_code} ({len(resp.text)} bytes)")
    except Exception as e:
        print(f"  {url} => ERROR: {e}")
