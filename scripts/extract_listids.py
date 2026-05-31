"""提取页面内联脚本，找省份listid映射"""
import requests
import re

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"})

resp = s.get("https://hudong.moe.gov.cn/qggxmd/", timeout=15)
html = resp.text

# 提取所有内联script
scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
print(f"Total inline scripts: {len(scripts)}")

for i, script in enumerate(scripts):
    if len(script) > 50:
        print(f"\n=== Script[{i}] len={len(script)} ===")
        # 找 listid 映射
        listids = re.findall(r'listid[=:]\s*["\']?(\d+)["\']?', script)
        if listids:
            print(f"  listids found: {listids[:10]}")
        # 找省份名
        provinces = re.findall(r'["\']([^"\']*(?:省|市|自治区)[^"\']*)["\']', script)
        if provinces:
            print(f"  provinces: {provinces[:10]}")
        # 找 getDataIndex 调用
        data_calls = re.findall(r'getDataIndex[^(]*\([^)]*\)', script)
        if data_calls:
            print(f"  getDataIndex calls: {data_calls[:5]}")
        # 找 getSelect 调用
        sel_calls = re.findall(r'getSelect[^(]*\([^)]*\)', script)
        if sel_calls:
            print(f"  getSelect calls: {sel_calls[:5]}")
        # 找带 listid 的行
        lines_with_listid = [l.strip() for l in script.split('\n') if 'listid' in l.lower() and len(l) > 20]
        if lines_with_listid:
            print(f"  Lines with listid:")
            for l in lines_with_listid[:10]:
                print(f"    {l[:150]}")
        # 打印前500字符
        if i == 0:
            print(f"  Preview: {script[:800]}")
