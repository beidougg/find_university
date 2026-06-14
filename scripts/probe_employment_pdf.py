"""探测就业质量报告 PDF 的可解析性

测试流程:
1. 尝试从 985 大学就业网找到最新就业质量报告 PDF
2. 下载并保存到 data/raw/
3. 用 pdfplumber 提取文本
4. 用正则匹配关键词
"""
import os
import re
import requests
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
})

KNOWN_PDF_URLS = [
    ("清华大学", "https://career.tsinghua.edu.cn/__local/5/CF/70/CA278A4BF8F5E3E4E7B4B0C1D6A_6DF9FDFE_1A2D7B.pdf"),
    ("北京大学", "https://scc.pku.edu.cn/attachment/cms/file/20241231/1735636252387_2024.pdf"),
    ("浙江大学", "http://www.career.zju.edu.cn/ueditor/net/upload/2024-12-31/2024_bysjyzlbg.pdf"),
    ("上海交通大学", "https://www.job.sjtu.edu.cn/eweb/jygl/jygl.so?modcode=jygl_xjzpxxfw&subsyscode=jyzpxxfw&type=viewxxfw&id=xxx"),
    ("复旦大学", "https://career.fudan.edu.cn/2024.pdf"),
    ("南京大学", "https://job.nju.edu.cn/2024.pdf"),
]

PATTERNS = {
    "employment_rate": [
        r"毕业去向落实率[：:\s]*(\d+\.?\d*)%",
        r"年终毕业去向落实率[：:\s]*(\d+\.?\d*)%",
        r"总体毕业去向落实率[：:\s]*(\d+\.?\d*)%",
        r"就业率[：:\s]*(\d+\.?\d*)%",
        r"毕业去向落实率.*?(\d+\.?\d*)\s*%",
    ],
    "postgraduate_rate": [
        r"国内升学[率比例]?[：:\s]*(\d+\.?\d*)%",
        r"境内升学[率比例]?[：:\s]*(\d+\.?\d*)%",
        r"国内[深读]造[率比例]?[：:\s]*(\d+\.?\d*)%",
        r"升学[率比例]?[：:\s]*(\d+\.?\d*)%",
    ],
    "avg_salary": [
        r"平均月薪[：:\s]*(\d[\d,]*)\s*元",
        r"平均薪酬[：:\s]*(\d[\d,]*)\s*元",
        r"月均收入[：:\s]*(\d[\d,]*)\s*元",
        r"平均月收入[：:\s]*(\d[\d,]*)\s*元",
        r"平均起薪[：:\s]*(\d[\d,]*)\s*元",
    ],
    "total_graduates": [
        r"毕业生总[人]?数[：:\s]*(\d[\d,]*)\s*人",
        r"毕业生共计[：:\s]*(\d[\d,]*)\s*人",
        r"实际毕业[生人]数[：:\s]*(\d[\d,]*)\s*人",
    ],
}


def download_pdf(url: str, save_path: Path) -> bool:
    try:
        resp = session.get(url, timeout=30, stream=True)
        if resp.status_code == 200 and "application/pdf" in resp.headers.get("Content-Type", ""):
            save_path.write_bytes(resp.content)
            return True
        elif resp.status_code == 200 and url.endswith(".pdf"):
            save_path.write_bytes(resp.content)
            return True
        else:
            print(f"    Not a PDF: status={resp.status_code}, content-type={resp.headers.get('Content-Type', '?')}")
            return False
    except Exception as e:
        print(f"    Download error: {e}")
        return False


def extract_and_match(pdf_path: Path, uni_name: str):
    import pdfplumber
    print(f"\n{'='*70}")
    print(f"  {uni_name} — {pdf_path.name}")
    print(f"{'='*70}")

    with pdfplumber.open(pdf_path) as pdf:
        print(f"  Pages: {len(pdf.pages)}")
        all_text = ""
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                all_text += text + "\n"

        print(f"  Total chars extracted: {len(all_text)}")

        found = {}
        for field, pattern_list in PATTERNS.items():
            for pat in pattern_list:
                matches = re.findall(pat, all_text)
                if matches:
                    values = [m.replace(",", "") for m in matches]
                    found[field] = values[:5]
                    break

        if found:
            print(f"  Matched fields:")
            for field, values in found.items():
                print(f"    {field:25s} = {values}")
        else:
            print(f"  No fields matched. First 500 chars:")
            print(f"    {all_text[:500]}")

        return found


def main():
    print("=" * 70)
    print("  探测就业质量报告 PDF")
    print("=" * 70)

    import pdfplumber

    for uni_name, url in KNOWN_PDF_URLS:
        print(f"\n[{uni_name}] {url[:80]}...")
        filename = f"{uni_name}_2024.pdf"
        save_path = RAW_DIR / uni_name / filename
        save_path.parent.mkdir(parents=True, exist_ok=True)

        if save_path.exists():
            print(f"  Already downloaded ({save_path.stat().st_size} bytes)")
            extract_and_match(save_path, uni_name)
            continue

        import time
        time.sleep(3)
        if download_pdf(url, save_path):
            print(f"  Downloaded: {save_path.stat().st_size} bytes")
            extract_and_match(save_path, uni_name)
        else:
            print(f"  Failed to download from direct URL")


if __name__ == "__main__":
    main()
