"""测试找到的API"""
import requests
import json

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
                  "Referer": "https://hudong.moe.gov.cn/qggxmd/"})

print("=" * 60)
print("教育部高校名单 API")
print("=" * 60)
for url in [
    "https://hudong.moe.gov.cn/school/wcmdata/getDataIndex.jsp?listid=10000101",
    "https://hudong.moe.gov.cn/school/wcmdata/getMoSelect.jsp?channid=51592",
    "https://hudong.moe.gov.cn/school/wcmdata/getDocumentList.jsp?listid=10000101&channid=51592",
    "https://www.moe.gov.cn/school/wcmdata/getDataIndex.jsp?listid=10000101",
]:
    try:
        resp = s.get(url, timeout=10)
        print(f"  {url}")
        print(f"    Status: {resp.status_code}, Length: {len(resp.text)}")
        if resp.status_code == 200:
            text = resp.text[:2000]
            print(f"    Preview: {text}")
            # 如果是 JSON
            if text.strip().startswith('[') or text.strip().startswith('{'):
                data = resp.json()
                print(f"    Parsed: {json.dumps(data, ensure_ascii=False)[:500]}")
    except Exception as e:
        print(f"  {url} => ERROR: {e}")

print()
print("=" * 60)
print("软科排名 - 尝试 Selenium-free 方式")
print("=" * 60)
# 软科排名可能有 SSR 渲染的静态数据
resp = s.get("https://www.shanghairanking.cn/rankings/bcur/2025", timeout=15, 
             headers={"Accept": "text/html,application/xhtml+xml"})
html = resp.text

# 搜索排名关键字如 "清华大学" 看附近的结构
idx = html.find("清华大学")
if idx > 0:
    print(f"  '清华大学' found at position {idx}")
    print(f"  Context: {html[idx-200:idx+500]}")
else:
    # 编码问题，可能用 Unicode
    idx = html.find("\\u6e05\\u534e\\u5927\\u5b66")
    if idx > 0:
        print(f"  Found unicode at {idx}")
        print(f"  Context: {html[idx-100:idx+300]}")
    else:
        print("  '清华大学' not found in HTML")

# 搜其他排名标志
for kw in ['排名', '总分', 'rank', 'score', 'list']:
    idx = html.find(kw)
    if idx > 0:
        print(f"  '{kw}' at {idx}: context={html[max(0,idx-50):idx+100]}")

# 看看有没有 rank-data 这样的 JSON
import re
json_blocks = re.findall(r'\{[^}]*"(?:univName|ranking|score|univCode)"[^}]*\}', html)
print(f"\n  JSON blocks with ranking data: {len(json_blocks)}")
for b in json_blocks[:3]:
    print(f"    {b[:200]}")

print()
print("=" * 60)
print("尝试 selenium/playwright 替代方案")
print("=" * 60)
print("  (跳过 - 太重)")
print("  结论: 软科页面为CSR(客户端渲染)，需要JS执行环境")
