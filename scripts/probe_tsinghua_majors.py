"""验证清华大学专业列表页是否可爬"""
import re
import requests
from bs4 import BeautifulSoup

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
})

print("="*60)
print("  清华大学 — 招生专业目录")
print("="*60)

url = "https://www.join-tsinghua.edu.cn/gnxs/zszyl.htm"
resp = session.get(url, timeout=15)
soup = BeautifulSoup(resp.text, "html.parser")
text = soup.get_text()

print(f"  Status: {resp.status_code}, Length: {len(resp.text)}")

major_names = [
    "计算机", "软件", "人工智能", "电子信息", "自动化", "机械",
    "电气", "土木", "建筑", "水利", "环境", "材料", "化工",
    "数学", "物理", "化学", "生物", "医学", "药学",
    "经济", "金融", "管理", "法学", "新闻", "外语", "哲学",
    "历史", "社会", "心理", "政治",
]

found_majors = []
for m in major_names:
    if m in text:
        count = text.count(m)
        found_majors.append((m, count))

found_majors.sort(key=lambda x: -x[1])
print(f"\n  匹配到的关键词 ({len(found_majors)}):")
for name, cnt in found_majors[:20]:
    print(f"    {name}: {cnt} 次")

# 找"专业"出现的位置，提取上下文
for kw, pattern in [
    ("招生专业目录", r"招生专业目录[^。]*"),
    ("专业设置", r"专业设置[^。]*"),
    ("本科专业", r"(?:本科专业|开设专业|招生专业)[^。]*"),
]:
    matches = re.findall(pattern, text)
    if matches:
        print(f"\n  📋 '{kw}' 上下文:")
        for m in matches[:5]:
            print(f"    {m[:200]}")

# 打印所有可见文本的前 2000 字
print(f"\n  === 页面纯文本（前2000字）===")
clean = re.sub(r'\s+', ' ', text).strip()[:2000]
print(f"  {clean}")
