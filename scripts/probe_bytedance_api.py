"""深挖字节跳动和华为校招页面的API"""
import json
import re
import requests

s = requests.Session()
s.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
})

print("="*70)
print("  1. 字节跳动 — 找内嵌JSON/API端点")
print("="*70)

resp = s.get("https://jobs.bytedance.com/campus/position", timeout=15)
html = resp.text

# 找 window.__INITIAL_STATE__ 或类似
for pattern_name, pattern in [
    ("__INITIAL_STATE__", r'window\.__INITIAL_STATE__\s*=\s*({.*?});'),
    ("__NUXT__", r'window\.__NUXT__\s*=\s*({.*?});'),
    ("__SSR_DATA__", r'__SSR_DATA__\s*=\s*({.*?});'),
    ("SELF_SSR_DATA", r'self\.__next_f\.push\(\[1,\s*"([^"]+)"'),
]:
    m = re.search(pattern, html[:50000], re.DOTALL)
    if m:
        print(f"  找到 {pattern_name}! len={len(m.group(1))}")
        try:
            data = json.loads(m.group(1))
            print(f"  Top keys: {list(data.keys())[:15]}")
            print(json.dumps(data, ensure_ascii=False)[:1500])
        except:
            print(f"  解析失败: {m.group(1)[:300]}")
        break
else:
    print("  未找到 SSR 数据")

# 找 script 中的 JSON
scripts = re.findall(r'<script[^>]*type="application/json"[^>]*>(.*?)</script>', html, re.DOTALL)
print(f"\n  JSON scripts found: {len(scripts)}")
for i, js in enumerate(scripts[:3]):
    try:
        data = json.loads(js)
        print(f"  Script[{i}]: keys={list(data.keys())[:10]}")
    except:
        print(f"  Script[{i}]: raw={js[:200]}")

# 找 API 端点
api_hints = re.findall(r'(?:api|/api/)[^\s"\'<>]+', html)
print(f"\n  潜在API端点: {len(api_hints)}")
for api in api_hints[:10]:
    print(f"    {api[:100]}")

# 找 job list 相关数据
job_vars = re.findall(r'(?:jobList|positionList|postList|recruitList)\s*[:=]\s*', html)
print(f"\n  Job list variables: {len(job_vars)}")
if job_vars:
    print("  (页面包含岗位列表数据)")

# 尝试字节跳动公开API
print(f"\n{'='*70}")
print(f"  2. 尝试字节跳动公开校招API")
print(f"{'='*70}")
for api_url in [
    "https://jobs.bytedance.com/api/v1/campus/position/list",
    "https://jobs.bytedance.com/api/v1/search/job/list",
    "https://job.bytedance.com/api/v1/campus/position/list",
]:
    try:
        resp = s.post(api_url, json={"limit": 5, "offset": 0}, timeout=10)
        print(f"  POST {api_url} → {resp.status_code} {resp.text[:300]}")
    except Exception as e:
        print(f"  POST {api_url} → ERROR: {e}")

    try:
        resp = s.get(api_url, timeout=10)
        print(f"  GET  {api_url} → {resp.status_code} {resp.text[:300]}")
    except Exception as e:
        print(f"  GET  {api_url} → ERROR: {e}")

print(f"\n{'='*70}")
print(f"  3. 华为 — 找岗位API")
print(f"{'='*70}")
resp = s.get("https://career.huawei.com/reccampportal/portal5/campus-recruitment.html", timeout=15)
html = resp.text
# 华为页面结构
keywords_found = []
for kw in ["positionName", "jobTitle", "recruit", "岗位名称", "招聘职位", "list", "data"]:
    cnt = html.count(kw)
    if cnt > 0:
        keywords_found.append(f"{kw}({cnt})")
print(f"  关键词: {', '.join(keywords_found)}")

# 找华为API
api_urls = re.findall(r'(?:url|src|href)\s*[:=]\s*["\']([^"\']*(?:api|query|list|search)[^"\']*)["\']', html)
print(f"  华为API端点: {api_urls[:10]}")
