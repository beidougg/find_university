"""探测头部企业校招页面"""
import time
import re
import requests

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
    "Accept-Language": "zh-CN,zh;q=0.9",
})

targets = [
    {
        "name": "华为",
        "urls": [
            "https://career.huawei.com/reccampportal/portal5/campus-recruitment.html",
            "https://career.huawei.com/reccampportal/campus4_index.html",
        ],
    },
    {
        "name": "腾讯",
        "urls": [
            "https://join.qq.com/",
        ],
    },
    {
        "name": "字节跳动",
        "urls": [
            "https://jobs.bytedance.com/campus/",
            "https://jobs.bytedance.com/campus/position",
        ],
    },
    {
        "name": "阿里巴巴",
        "urls": [
            "https://talent.alibaba.com/campus/",
            "https://careers.aliyun.com/campus",
        ],
    },
    {
        "name": "国家电网",
        "urls": [
            "https://zhaopin.sgcc.com.cn/",
        ],
    },
    {
        "name": "比亚迪",
        "urls": [
            "https://job.byd.com/portal/pc/campus",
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
            print(f"  {url:70s} → status={resp.status_code}, len={len(resp.text)}")
            if resp.status_code == 200:
                html = resp.text[:3000]
                keywords = ["专业", "计算机", "电子", "通信", "软件", "招聘", "岗位", "要求", "学历", "本科", "硕士"]
                for kw in keywords:
                    if kw in html:
                        positions = [(m.start(), m.group()) for m in re.finditer(kw, html)]
                        context = ""
                        for pos, match in positions[:3]:
                            start = max(0, pos - 30)
                            end = min(len(html), pos + 80)
                            context += f" ...{html[start:end]}... "
                        print(f"    ✅ '{kw}': {context[:200]}")
                        break
        except Exception as e:
            print(f"  {url:70s} → ERROR: {str(e)[:60]}")
