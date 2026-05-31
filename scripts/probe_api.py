"""找API端点"""
import requests
import re
import json

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"})

print("=" * 60)
print("1. 教育部高校名单 - 找JS中的API")
print("=" * 60)
resp = s.get("https://hudong.moe.gov.cn/qggxmd/", timeout=15)
html = resp.text
# 找JS文件引用
scripts = re.findall(r'<script[^>]*src="([^"]+)"[^>]*>', html)
print(f"  JS files: {scripts}")
# 找 XHR/fetch URL
api_hints = re.findall(r'(?:url|api|ajax|fetch)\s*[:=]\s*["\']([^"\']+)["\']', html, re.IGNORECASE)
print(f"  API hints: {api_hints}")
# 找 ./api 之类
for js in scripts:
    if '/qggxmd/' in js or '/api/' in js.lower():
        print(f"  Interesting: {js}")

print()
print("=" * 60)
print("2. 教育部高校名单 - 尝试常见API")
print("=" * 60)
for path in [
    "/api/qggxmd",
    "/qggxmd/api/list",
    "/api/school/list",
    "/qggxmd/list",
]:
    for base in ["https://hudong.moe.gov.cn", "https://www.moe.gov.cn"]:
        url = base + path
        try:
            resp = s.get(url, timeout=8, allow_redirects=False)
            if resp.status_code == 200:
                print(f"  {url} => {resp.status_code} ({len(resp.text)} bytes)")
                print(f"    Preview: {resp.text[:300]}")
        except:
            pass

print()
print("=" * 60)
print("3. 软科排名 - 尝试不同API type")
print("=" * 60)
for type_val in ["", "bcur", "cn", "ranking", "cur", "best-chinese-universities"]:
    for year in [2025, 2024]:
        for url_tpl in [
            f"https://www.shanghairanking.cn/api/pub/v1/bcur?year={year}&type={type_val}",
            f"https://www.shanghairanking.cn/api/pub/v1/bcur?year={year}",
        ]:
            if type_val == "" and "type=" in url_tpl:
                url_tpl = url_tpl.replace("&type=", "")
            try:
                resp = s.get(url_tpl, timeout=8)
                data = resp.json()
                if data.get("code") == 0 or "data" in data:
                    print(f"  SUCCESS: {url_tpl}")
                    print(f"    {json.dumps(data, ensure_ascii=False)[:800]}")
                    break
                else:
                    err = data.get("msg", str(data))[:80]
                    # print(f"  {url_tpl} => {resp.status_code} msg={err}")
            except:
                pass

print()
print("=" * 60)
print("4. 软科排名 - 从HTML提取数据")
print("=" * 60)
resp = s.get("https://www.shanghairanking.cn/rankings/bcur/2025", timeout=15)
html = resp.text
# 找 script 中的完整数据
scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
for i, script in enumerate(scripts):
    if 'window.__NUXT__' in script or '__NUXT__' in script:
        print(f"  Found __NUXT__ in script[{i}], len={len(script)}")
        # 提取JSON
        m = re.search(r'__NUXT__\s*=\s*({.*?});', script, re.DOTALL)
        if m:
            try:
                data = json.loads(m.group(1))
                print(f"  Top keys: {list(data.keys())[:15]}")
                print(f"  Preview: {json.dumps(data, ensure_ascii=False)[:1000]}")
            except:
                print(f"  Parse failed: {m.group(1)[:300]}")
    # 其他可能的变量
    for var_name in ['rankings', 'list', 'universities', 'univData', 'uniData']:
        m = re.search(rf'(?:let|const|var)\s+{var_name}\s*=\s*(\[.*?\]);', script[:5000], re.DOTALL)
        if m:
            print(f"  Found '{var_name}' in script[{i}], len={len(m.group(1))}")
            print(f"  Preview: {m.group(1)[:300]}")
