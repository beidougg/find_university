"""批量扫描 listid 找到所有省份"""
import requests
import re

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"})

provinces = {}
for listid in range(10000001, 10000200):
    url = f"https://www.moe.gov.cn/school/wcmdata/getDataIndex.jsp?listid={listid}"
    try:
        resp = s.get(url, timeout=5)
        if len(resp.text) > 100:
            names = re.findall(r'<td>(?:\d+)</td>\s*<td>([^<]+)</td>', resp.text)
            if names:
                # 找到省份：取第一个大学名或从其它方式推断
                # 检查是否有 page 信息
                mpage = re.findall(r'mpage.*?value="(\d+)"', resp.text)
                pages = int(mpage[0]) if mpage else 1
                
                # 从大学所在省推断
                locations = re.findall(r'<td>(?:[^<]+)</td>\s*<td>([^<]+)</td>\s*<td>([^<]+)</td>\s*<td>([^<]+)</td>', resp.text)
                if locations:
                    province = locations[0][2]  # 所在地
                else:
                    province = "unknown"
                
                provinces[listid] = {
                    "province": province,
                    "count": len(names),
                    "pages": pages,
                    "sample": names[:3]
                }
    except:
        pass

print(f"Found {len(provinces)} listids with data:\n")
for lid, info in sorted(provinces.items()):
    print(f"  {lid}: {info['province']:10s} {info['count']:3d} unis, {info['pages']} pages  ({', '.join(info['sample'])})")
