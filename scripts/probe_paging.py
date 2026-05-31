"""找分页参数"""
import requests
import re

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"})

# 尝试各种分页参数
for param in ["pagesize=10000", "ps=10000", "size=10000", "pageSize=10000", 
              "rows=10000", "count=10000", "limit=10000", "show=10000",
              "page=1&pagesize=10000", "curpage=1&pagesize=10000"]:
    url = f"https://www.moe.gov.cn/school/wcmdata/getDataIndex.jsp?listid=10000101&{param}"
    resp = s.get(url, timeout=10)
    rows = len(re.findall(r'<tr[^>]*>.*?</tr>', resp.text, re.DOTALL))
    print(f"  {param:40s} => {len(resp.text):6d} bytes, {rows} rows")

# 尝试不同的 listid
print()
for listid in ["10000101", "10000001", "10000022", "20170614"]:
    url = f"https://www.moe.gov.cn/school/wcmdata/getDataIndex.jsp?listid={listid}"
    resp = s.get(url, timeout=10)
    print(f"  listid={listid} => {len(resp.text)} bytes, {len(re.findall(r'<tr[^>]*>.*?</tr>', resp.text, re.DOTALL))} rows")
    if len(resp.text) > 1000:
        print(f"    First: {resp.text[:200]}")

# 尝试用 moe.gov.cn 的其他 JSP 端点
print()
for endpoint in [
    "https://www.moe.gov.cn/jyb_xxgk/s5743/s5744/A08/202406/t20240621_1090657.html",
    "https://www.moe.gov.cn/jyb_xxgk/s5743/s5744/A08/",
    "https://www.moe.gov.cn/jyb_xxgk/s5743/s5744/202406/t20240621_1090657.html",
]:
    resp = s.get(endpoint, timeout=10)
    print(f"  {endpoint[:80]} => {resp.status_code}, {len(resp.text)} bytes")
    if resp.status_code == 200 and len(resp.text) > 5000:
        # find links to data files
        xls = re.findall(r'href="([^"]*\.xls[^"]*)"', resp.text)
        pdf = re.findall(r'href="([^"]*\.pdf[^"]*)"', resp.text)
        doc = re.findall(r'href="([^"]*\.doc[^"]*)"', resp.text)
        print(f"    XLS: {xls[:3]}, PDF: {pdf[:3]}, DOC: {doc[:3]}")
        # find attachment links
        att = re.findall(r'href="([^"]*附件[^"]*)"', resp.text)
        print(f"    Attachments: {att[:5]}")
