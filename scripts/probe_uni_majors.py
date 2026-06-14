"""探测大学官网是否有可爬的专业列表页"""
import re
import time
import requests
from urllib.parse import urljoin

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
    "Accept-Language": "zh-CN,zh;q=0.9",
})

targets = [
    {
        "name": "清华大学",
        "urls": [
            "https://www.join-tsinghua.edu.cn/",
            "https://www.tsinghua.edu.cn/zsxx.htm",
            "https://www.tsinghua.edu.cn/bkzsw.htm",
        ],
    },
    {
        "name": "北京大学",
        "urls": [
            "https://www.gotopku.cn/",
            "https://www.gotopku.cn/programa.html",
        ],
    },
    {
        "name": "浙江大学",
        "urls": [
            "https://zdzsc.zju.edu.cn/",
            "https://zdzsc.zju.edu.cn/bkzsw/",
        ],
    },
    {
        "name": "华中科技大学",
        "urls": [
            "https://zsb.hust.edu.cn/",
            "https://zsb.hust.edu.cn/zyjs/zyjs.htm",
        ],
    },
    {
        "name": "武汉大学",
        "urls": [
            "https://aoff.whu.edu.cn/",
            "https://aoff.whu.edu.cn/xxgk.htm",
        ],
    },
]

for t in targets:
    print(f"\n{'='*60}")
    print(f"  [{t['name']}]")
    print(f"{'='*60}")
    for url in t["urls"]:
        try:
            time.sleep(2)
            resp = session.get(url, timeout=15, allow_redirects=True)
            print(f"  {url[:70]} → {resp.status_code} ({len(resp.text)} bytes)")

            if resp.status_code == 200 and len(resp.text) > 500:
                html = resp.text

                # 找专业名称匹配
                major_matches = re.findall(
                    r'(?:计算机科学与技术|软件工程|电子信息|自动化|机械工程|'
                    r'电气工程|土木工程|临床医学|金融学|法学|数学与应用数学|'
                    r'人工智能|通信工程|材料科学与工程)',
                    html
                )
                unique = list(set(major_matches))
                if unique:
                    print(f"    ✅ 匹配到 {len(major_matches)} 个专业名: {unique[:8]}")

                # 找专业列表容器
                list_patterns = re.findall(
                    r'(?:专业名称|本科专业|招生专业|专业目录|开设专业)',
                    html
                )
                if list_patterns:
                    print(f"    📋 找到专业列表标记: {len(list_patterns)} 处")

                # 找链接（招生/专业相关）
                links = re.findall(
                    r'<a[^>]*href="([^"]*)"[^>]*>([^<]*)</a>',
                    html
                )
                major_links = [
                    (href, text.strip())
                    for href, text in links
                    if any(kw in text for kw in ["专业", "招生", "院系", "学科", "本科"])
                    and len(text.strip()) < 100
                ]
                for href, text in major_links[:10]:
                    full_url = urljoin(url, href)
                    print(f"    🔗 {text[:50]}: {full_url[:100]}")
                if len(major_links) > 10:
                    print(f"    ... 还有 {len(major_links) - 10} 条链接")

        except Exception as e:
            print(f"    ❌ {str(e)[:80]}")
