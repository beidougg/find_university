"""探索完整高校列表页面"""
import requests
import re

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"})

# 访问主列表页
url = "http://www.moe.gov.cn/mdcx/qggdxxmd/202306/t20230619_10000101.html"
resp = s.get(url, timeout=15)
html = resp.text
print(f"Status: {resp.status_code}, Length: {len(html)}")
print(f"Encoding: {resp.encoding}")

# 找下载链接
links = re.findall(r'href="([^"]*(?:\.xls|\.xlsx|\.csv|\.doc)[^"]*)"', html)
print(f"\nDownload links: {links}")

# 找 JS 变量
import json
m = re.search(r'var\s+tjlist\s*=\s*(\[.*?\]);', html, re.DOTALL)
if m:
    print(f"\ntjlist found: {m.group(1)[:500]}")

# 找 select options
options = re.findall(r'<option[^>]*value="([^"]*)"[^>]*>([^<]*)</option>', html)
print(f"\nSelect options ({len(options)}):")
for val, label in options[:5]:
    print(f"  {val}: {label}")

# 找 JS 文件
scripts = re.findall(r'<script[^>]*src="([^"]*)"[^>]*>', html)
print(f"\nJS files:")
for s in scripts:
    print(f"  {s}")

# 看 JS 中的数据逻辑
print("\n=== Looking for complete data ===")
# 关键：找 qggxlist 或类似变量
for var_name in ['qggxlist', 'dataList', 'schools', 'universities', 'allData']:
    m = re.search(rf'(?:var|let|const)\s+{var_name}\s*=\s*(.*?);', html, re.DOTALL)
    if m:
        print(f"\n{var_name} found! Length: {len(m.group(1))}")
        print(f"  {m.group(1)[:300]}")

# 提取省份列表
print("\n=== Province list ===")
# look for province patterns
province_matches = re.findall(r'"([^"]*?(?:省|自治区|北京市|天津市|上海市|重庆市))"', html)
print(f"Provinces in JS: {province_matches[:20]}")

# Let me also check if there's a direct way to get the "全 国" listid
print("\n=== CSV/XLS link search ===")
# Sometimes MOE provides direct download
resp2 = s.get("https://www.moe.gov.cn/jyb_xxgk/s5743/s5744/", timeout=10)
links2 = re.findall(r'href="([^"]*(?:xls|xlsx)[^"]*)"', resp2.text)
print(f"XLS links: {links2}")
# find any attachment
atts = re.findall(r'href="([^"]*202[3456][^"]*(?:xls|xlsx|名单)[^"]*)"', resp2.text)
print(f"2023-2026 attachments: {atts}")
