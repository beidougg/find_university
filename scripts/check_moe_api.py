"""验证教育部API完整数据"""
import requests
import re

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"})

resp = s.get("https://www.moe.gov.cn/school/wcmdata/getDataIndex.jsp?listid=10000101", timeout=30)
html = resp.text
print(f"Total response: {len(html)} bytes")
print(f"Total response: {len(html)} chars")

# 解析所有行
rows = re.findall(r'<tr[^>]*>.*?</tr>', html, re.DOTALL)
print(f"Total <tr> rows: {len(rows)}")

# 打印最后几行
print("\n=== First 3 rows ===")
for row in rows[:3]:
    print(f"  {row[:300]}")

print("\n=== Last 3 rows ===")
for row in rows[-3:]:
    print(f"  {row[:300]}")

# 提取所有大学
universities = []
for row in rows:
    cells = re.findall(r'<td[^>]*>(.*?)</td>', row, re.DOTALL)
    if len(cells) >= 4:
        # Clean HTML tags
        for i in range(len(cells)):
            cells[i] = re.sub(r'<[^>]+>', '', cells[i]).strip().replace('\r', '').replace('\n', '')
        if cells[1] and cells[1] != '学校名称':  # skip header row
            universities.append({
                "seq": cells[0],
                "name": cells[1],
                "code": cells[2] if len(cells) > 2 else "",
                "govern": cells[3] if len(cells) > 3 else "",
                "location": cells[4] if len(cells) > 4 else "",
                "level": cells[5] if len(cells) > 5 else "",
            })

print(f"\n=== Parsed universities: {len(universities)} ===")
np = sum(1 for u in universities if u['govern'] != '')
print(f"  With governing body: {np}")

for u in universities[:5]:
    print(f"  {u}")
print("  ...")
for u in universities[-3:]:
    print(f"  {u}")
