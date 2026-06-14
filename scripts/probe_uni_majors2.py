"""深挖返回200的大学页面，找专业列表"""
import re
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
    "Accept-Language": "zh-CN,zh;q=0.9",
})

deep_probes = [
    {
        "name": "华中科技大学",
        "base": "https://zsb.hust.edu.cn/",
        "sub_paths": ["zyjs.htm", "zyjs/zyjs.htm", "xyjs.htm", "zy.htm"],
    },
    {
        "name": "浙江大学",
        "base": "https://zdzsc.zju.edu.cn/",
        "sub_paths": ["bkzsw/zyjs.htm", "bkzsw/zyjs/zyjs.htm", "zyjs.htm"],
    },
    {
        "name": "武汉大学",
        "base": "https://aoff.whu.edu.cn/",
        "sub_paths": ["zyjs.htm", "zyjs/zyjs.htm", "xxgk/zyjs.htm"],
    },
    {
        "name": "清华大学",
        "base": "https://www.join-tsinghua.edu.cn/",
        "sub_paths": ["zy.htm", "zysz.htm", "bkzsw/zyjs.htm"],
    },
]

for t in deep_probes:
    print(f"\n{'='*60}")
    print(f"  [{t['name']}] — 深度扫描")
    print(f"{'='*60}")

    for sub in t["sub_paths"]:
        url = urljoin(t["base"], sub)
        try:
            time.sleep(1.5)
            resp = session.get(url, timeout=15, allow_redirects=True)
            if resp.status_code == 200 and len(resp.text) > 500:
                print(f"\n  ✅ {sub} → {len(resp.text)} bytes")

                soup = BeautifulSoup(resp.text, "html.parser")
                text = soup.get_text()

                # 统计专业名出现次数
                known_majors = [
                    "计算机科学与技术", "软件工程", "人工智能", "电子信息工程",
                    "通信工程", "自动化", "电气工程及其自动化", "机械设计制造及其自动化",
                    "临床医学", "土木工程", "金融学", "会计学", "法学",
                    "数学与应用数学", "物理学", "化学", "生物科学",
                    "材料科学与工程", "能源与动力工程", "环境工程", "经济学",
                    "新闻学", "英语", "汉语言文学", "工商管理", "行政管理",
                ]
                found = []
                for m in known_majors:
                    if m in text:
                        found.append(m)
                if found:
                    print(f"  匹配专业 ({len(found)}): {', '.join(found[:15])}")

                # 找所有链接
                links = [(a.get("href", ""), a.get_text(strip=True)) for a in soup.find_all("a")]
                major_links = [
                    (href, txt)
                    for href, txt in links
                    if any(kw in txt for kw in ["专业", "招生", "院系", "学科", "本科"])
                    and len(txt) < 80
                ]
                for href, txt in major_links[:15]:
                    full = urljoin(url, href)
                    print(f"  🔗 {txt[:60]}: {full[:120]}")

            elif resp.status_code == 200:
                print(f"  📄 {sub} → {resp.status_code} (small: {len(resp.text)} bytes)")
        except Exception as e:
            print(f"  ❌ {sub} → {str(e)[:60]}")

    # 同时检查主页的链接
    try:
        time.sleep(1.5)
        resp = session.get(t["base"], timeout=15, allow_redirects=True)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            print(f"\n  📍 主页 ({len(resp.text)} bytes) — 专业相关链接:")
            links = [(a.get("href", ""), a.get_text(strip=True)) for a in soup.find_all("a")]
            major_links = [
                (href, txt)
                for href, txt in links
                if any(kw in txt for kw in ["专业", "院系", "学科", "本科招生"])
                and len(txt) < 80
            ]
            for href, txt in major_links[:15]:
                full = urljoin(t["base"], href)
                print(f"  🔗 {txt[:60]}: {full[:120]}")
    except:
        pass
