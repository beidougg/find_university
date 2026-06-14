"""第二阶段探测：用搜索引擎找真实就业报告URL"""
import re
import time
import requests
from pathlib import Path
import pdfplumber

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "zh-CN,zh;q=0.9",
})

PATTERNS = {
    "employment_rate": [
        r"毕业去向落实率[：:\s]*(\d+\.?\d*)\s*%",
        r"年终毕业去向落实率[：:\s]*(\d+\.?\d*)\s*%",
        r"总体毕业去向落实率[：:\s]*(\d+\.?\d*)\s*%",
        r"就业率[：:\s]*(\d+\.?\d*)\s*%",
    ],
    "postgraduate_rate": [
        r"国内升学[率比例]?[：:\s]*(\d+\.?\d*)\s*%",
        r"境内升学[率比例]?[：:\s]*(\d+\.?\d*)\s*%",
        r"升学[率比例]?[：:\s]*(\d+\.?\d*)\s*%",
    ],
    "avg_salary": [
        r"平均月薪[：:\s]*(\d[\d,]*)\s*元",
        r"平均薪酬[：:\s]*(\d[\d,]*)\s*元",
        r"月均收入[：:\s]*(\d[\d,]*)\s*元",
        r"平均月收入[：:\s]*(\d[\d,]*)\s*元",
    ],
    "total_graduates": [
        r"毕业生总[人]?数[：:\s]*(\d[\d,]*)\s*人",
        r"毕业生共计[：:\s]*(\d[\d,]*)\s*人",
    ],
    "abroad_rate": [
        r"出国[（(]境[）)]\s*[率比例]?[：:\s]*(\d+\.?\d*)\s*%",
        r"出国率[：:\s]*(\d+\.?\d*)\s*%",
        r"境外[深升]学[率比例]?[：:\s]*(\d+\.?\d*)\s*%",
    ],
}

UNI_SEARCH = [
    {
        "name": "清华大学",
        "search_urls": [
            "https://career.tsinghua.edu.cn/jyzl.htm",
            "https://career.tsinghua.edu.cn/jyzl/jyzl.htm",
        ],
    },
    {
        "name": "浙江大学",
        "search_urls": [
            "http://www.career.zju.edu.cn/jyzl.htm",
            "http://www.career.zju.edu.cn/jyzl/jyzl.htm",
        ],
    },
    {
        "name": "上海交通大学",
        "search_urls": [
            "https://www.job.sjtu.edu.cn/jyzl.htm",
        ],
    },
    {
        "name": "华中科技大学",
        "search_urls": [
            "http://job.hust.edu.cn/jyzl.htm",
        ],
    },
    {
        "name": "武汉大学",
        "search_urls": [
            "https://www.xsjy.whu.edu.cn/jyzl.htm",
        ],
    },
]


def find_pdf_links(url: str) -> list[str]:
    try:
        resp = session.get(url, timeout=15, allow_redirects=True)
        if resp.status_code != 200:
            return []
        html = resp.text
        pdf_links = re.findall(r'href="([^"]+\.pdf[^"]*)"', html)
        full_links = []
        for link in pdf_links:
            if link.startswith("http"):
                full_links.append(link)
            elif link.startswith("/"):
                base = re.match(r'(https?://[^/]+)', url).group(1)
                full_links.append(base + link)
        return full_links
    except Exception as e:
        print(f"    Error: {e}")
        return []


def extract_text_from_pdf(pdf_path: Path) -> str:
    all_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                all_text += text + "\n"
    return all_text


def try_extract_employment(text: str, uni_name: str, year: int) -> dict | None:
    result = {"university_name": uni_name, "year": year, "source_url": ""}
    found_any = False

    for field, pattern_list in PATTERNS.items():
        for pat in pattern_list:
            matches = re.findall(pat, text)
            if matches:
                val = float(matches[0].replace(",", ""))
                result[field] = val
                found_any = True
                break

    return result if found_any else None


def main():
    for uni in UNI_SEARCH:
        name = uni["name"]
        print(f"\n{'='*60}")
        print(f"  [{name}] 搜索就业报告...")
        print(f"{'='*60}")

        for search_url in uni["search_urls"]:
            print(f"  尝试: {search_url}")
            pdf_links = find_pdf_links(search_url)
            if pdf_links:
                print(f"  找到 {len(pdf_links)} 个 PDF 链接")
                break
        else:
            print(f"  未找到 PDF 链接")
            continue

        for pdf_url in pdf_links[:3]:
            if "2024" not in pdf_url and "2025" not in pdf_url:
                continue
            print(f"\n  → 下载: {pdf_url[:100]}...")
            time.sleep(3)

            safe_name = name
            uni_dir = RAW_DIR / safe_name
            uni_dir.mkdir(parents=True, exist_ok=True)

            pdf_name = pdf_url.split("/")[-1].split("?")[0]
            if not pdf_name.endswith(".pdf"):
                pdf_name += ".pdf"
            save_path = uni_dir / pdf_name

            try:
                resp = session.get(pdf_url, timeout=60)
                if resp.status_code != 200 or len(resp.content) < 1000:
                    print(f"  ❌ 下载失败: status={resp.status_code}")
                    continue
                save_path.write_bytes(resp.content)
                print(f"  ✅ 下载成功: {len(resp.content)} bytes")

                if save_path.stat().st_size < 1000:
                    print(f"  ❌ 文件太小，可能不是有效PDF")
                    continue

                text = extract_text_from_pdf(save_path)
                print(f"  📄 提取文本: {len(text)} chars")

                result = try_extract_employment(text, name, 2024)
                if result:
                    print(f"  🎯 匹配到的字段:")
                    for k, v in result.items():
                        print(f"      {k}: {v}")
                else:
                    print(f"  ⚠️ 未匹配到字段，前500字:")
                    print(f"      {text[:500]}")
                return result
            except Exception as e:
                print(f"  ❌ 解析失败: {e}")
                continue

    return None


if __name__ == "__main__":
    result = main()
    print(f"\n最终结果: {result}")
