"""探测各数据源的 HTML 结构"""
import requests
import re

print("=" * 60)
print("1. 教育部高校名单 (hudong.moe.gov.cn)")
print("=" * 60)
try:
    resp = requests.get("https://hudong.moe.gov.cn/qggxmd/", timeout=15)
    html = resp.text
    print(f"  Status: {resp.status_code}, Length: {len(html)}")
    tables = re.findall(r'<table[^>]*>', html)
    print(f"  Tables found: {len(tables)}")
    rows = re.findall(r'<tr[^>]*>(.*?)</tr>', html, re.DOTALL)
    print(f"  TR rows: {len(rows)}")
    for i, row in enumerate(rows[:5]):
        text = re.sub(r'<[^>]+>', '|', row).replace('\n', ' ')[:300]
        print(f"    [{i}] {text}")
except Exception as e:
    print(f"  ERROR: {e}")

print()
print("=" * 60)
print("2. 软科排名 (shanghairanking.cn)")
print("=" * 60)
try:
    resp = requests.get(
        "https://www.shanghairanking.cn/rankings/bcur/2025",
        timeout=15,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}
    )
    html = resp.text
    print(f"  Status: {resp.status_code}, Length: {len(html)}")
    
    # 找 JSON 嵌入数据
    import json
    # 尝试找 __NUXT__ 或 window.__INITIAL_STATE__
    for pattern in [r'window\.__INITIAL_STATE__\s*=\s*({.*?});', r'__NUXT__\s*=\s*({.*?});']:
        m = re.search(pattern, html, re.DOTALL)
        if m:
            print(f"  Pattern matched! Length: {len(m.group(1))}")
            try:
                data = json.loads(m.group(1))
                print(f"  JSON keys: {list(data.keys())[:10]}")
            except:
                print(f"  JSON parse failed, preview: {m.group(1)[:200]}")
            break
    else:
        # 找 unirsityData 之类的变量
        vars_found = re.findall(r'(var|const|let)\s+(\w+)\s*=\s*', html)
        print(f"  JS vars found: {vars_found[:15]}")
        
        # 直接找排名相关数据
        if 'univNameCn' in html or 'ranking' in html.lower():
            # 提取 <script> 标签中可能的数据
            scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
            for i, s in enumerate(scripts):
                if 'ranking' in s.lower() or 'univ' in s.lower():
                    print(f"  Script[{i}]: len={len(s)}, preview={s[:300]}")
                    break
except Exception as e:
    print(f"  ERROR: {e}")

print()
print("=" * 60)
print("3. 软科排名 API")
print("=" * 60)
try:
    # 尝试软科公开的 API 接口
    for url in [
        "https://www.shanghairanking.cn/api/pub/v1/bcur?year=2025",
        "https://www.shanghairanking.cn/api/pub/v1/bcur",
    ]:
        try:
            resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            print(f"  {url} => {resp.status_code}")
            if resp.status_code == 200:
                data = resp.json()
                print(f"  Response keys: {list(data.keys())[:10]}")
                if 'data' in data:
                    print(f"  data type: {type(data['data'])}, len: {len(data['data']) if isinstance(data['data'], list) else 'N/A'}")
                break
        except Exception as e:
            print(f"  {url} => ERROR: {e}")
except Exception as e:
    print(f"  ERROR: {e}")

print()
print("=" * 60)
print("4. 教育部本科专业目录")
print("=" * 60)
try:
    resp = requests.get("http://www.moe.gov.cn/srcsite/A08/moe_1034/", timeout=15)
    html = resp.text
    print(f"  Status: {resp.status_code}, Length: {len(html)}")
    # 找最新的专业目录链接
    links = re.findall(r'href="([^"]*普通高等学校本科专业目录[^"]*)"', html)
    if not links:
        links = re.findall(r'href="([^"]*本科专业目录[^"]*)"', html)
    if not links:
        links = re.findall(r'href="([^"]*专业目录[^"]*)"', html)
    print(f"  专业目录链接: {links[:5]}")
    # 看看有什么链接
    all_links = re.findall(r'href="([^"]*)"', html)
    print(f"  Total links: {len(all_links)}")
    for l in all_links[:10]:
        print(f"    {l[:120]}")
except Exception as e:
    print(f"  ERROR: {e}")
