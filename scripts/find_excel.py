"""找教育部官方Excel附件和省级分页"""
import requests
import re
import json

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
                  "Referer": "https://hudong.moe.gov.cn/qggxmd/"})

# 方法1: 查看省级列表页面 
print("=" * 60)
print("1. 获取省份列表")
print("=" * 60)
resp = s.get("https://hudong.moe.gov.cn/school/wcmdata/getMoSelect.jsp?channid=51592", timeout=10)
print(f"  Province select data: {resp.text}")
# 解析 JSON
try:
    provinces = resp.json()
    print(f"  Found {len(provinces)} entries")
    for p in provinces[:5]:
        print(f"    {p}")
except:
    pass

# 方法2: 尝试用 post 方式获取全部数据
print()
print("=" * 60)
print("2. POST 方式获取数据")
print("=" * 60)
for post_url in [
    "https://hudong.moe.gov.cn/school/wcmdata/getDataIndex.jsp",
    "https://www.moe.gov.cn/school/wcmdata/getDataIndex.jsp",
]:
    for body_tpl in [
        "listid=10000101&pagesize=3000",
        "listid=10000101&page=1&rows=3000",
    ]:
        try:
            resp = s.post(post_url, data=body_tpl, timeout=10,
                          headers={"Content-Type": "application/x-www-form-urlencoded"})
            rows = len(re.findall(r'<tr[^>]*>', resp.text))
            print(f"  POST {post_url} body={body_tpl} => {len(resp.text)}b, {rows} rows")
        except Exception as e:
            print(f"  ERROR: {e}")

# 方法3: 找Excel文件
print()
print("=" * 60)
print("3. 搜索Excel附件")
print("=" * 60)
# 教育部新闻页面 - 找最新高校名单公告
resp = s.get("https://www.moe.gov.cn/jyb_xxgk/s5743/s5744/A08/", timeout=15)
html = resp.text
# 找所有链接
links = re.findall(r'<a[^>]*href="([^"]*)"[^>]*>([^<]*)</a>', html)
for href, title in links:
    if '高校名单' in title or '高等学校' in title or '高等' in title:
        print(f"  {title[:60]}: {href}")
    if href.endswith('.xls') or href.endswith('.xlsx') or href.endswith('.xls?'):
        print(f"  EXCEL: {title[:60]}: {href}")

# 方法4: 百度搜索教育部Excel
print()
print("=" * 60)
print("4. 直接访问教育部最新高校名单页面")
print("=" * 60)
resp = s.get("https://www.moe.gov.cn/jyb_xxgk/s5743/s5744/", timeout=15)
html = resp.text
links = re.findall(r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', html)
for href, title in links:
    clean_title = re.sub(r'<[^>]+>', '', title).strip()
    if '2024' in href or '2025' in href or '2026' in href:
        if '高校' in clean_title or '学校' in clean_title or '名单' in clean_title:
            print(f"  {clean_title[:80]}: {href}")

# 方法5: 遍历省级 listid
print()
print("=" * 60)
print("5. 省级数据 - 尝试分省获取")
print("=" * 60)
# 从 getMoSelect 获取到的是各地市的筛选数据，但实际的省级数据需要不同的 listid
# 试试省级第一页
for listid in ["10000101", "10000102", "10000103"]:
    url = f"https://www.moe.gov.cn/school/wcmdata/getDataIndex.jsp?listid={listid}"
    resp = s.get(url, timeout=10)
    names = re.findall(r'<td>(?:[\d]+)</td><td>([^<]+)</td>', resp.text)
    print(f"  listid={listid}: {len(names)} unis, first: {names[:3]}")
