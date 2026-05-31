import logging
import re

from src.collectors.base import BaseCollector
from src.models.university import University

logger = logging.getLogger(__name__)

MOE_API = "https://www.moe.gov.cn/school/wcmdata/getDataIndex.jsp"

LEVEL_FROM_SEED: dict[str, str] = {}
TYPE_FROM_SEED: dict[str, str] = {}

SEED_LEVEL_TYPE: list[dict] = [
    {"name": "北京大学", "level": "985", "type": "综合"},
    {"name": "中国人民大学", "level": "985", "type": "综合"},
    {"name": "清华大学", "level": "985", "type": "综合"},
    {"name": "北京航空航天大学", "level": "985", "type": "理工"},
    {"name": "北京理工大学", "level": "985", "type": "理工"},
    {"name": "中国农业大学", "level": "985", "type": "农林"},
    {"name": "北京师范大学", "level": "985", "type": "师范"},
    {"name": "中央民族大学", "level": "985", "type": "民族"},
    {"name": "南开大学", "level": "985", "type": "综合"},
    {"name": "天津大学", "level": "985", "type": "理工"},
    {"name": "大连理工大学", "level": "985", "type": "理工"},
    {"name": "东北大学", "level": "985", "type": "理工"},
    {"name": "吉林大学", "level": "985", "type": "综合"},
    {"name": "哈尔滨工业大学", "level": "985", "type": "理工"},
    {"name": "复旦大学", "level": "985", "type": "综合"},
    {"name": "同济大学", "level": "985", "type": "理工"},
    {"name": "上海交通大学", "level": "985", "type": "综合"},
    {"name": "华东师范大学", "level": "985", "type": "师范"},
    {"name": "南京大学", "level": "985", "type": "综合"},
    {"name": "东南大学", "level": "985", "type": "综合"},
    {"name": "浙江大学", "level": "985", "type": "综合"},
    {"name": "中国科学技术大学", "level": "985", "type": "理工"},
    {"name": "厦门大学", "level": "985", "type": "综合"},
    {"name": "山东大学", "level": "985", "type": "综合"},
    {"name": "中国海洋大学", "level": "985", "type": "综合"},
    {"name": "武汉大学", "level": "985", "type": "综合"},
    {"name": "华中科技大学", "level": "985", "type": "理工"},
    {"name": "湖南大学", "level": "985", "type": "综合"},
    {"name": "中南大学", "level": "985", "type": "综合"},
    {"name": "中山大学", "level": "985", "type": "综合"},
    {"name": "华南理工大学", "level": "985", "type": "理工"},
    {"name": "四川大学", "level": "985", "type": "综合"},
    {"name": "电子科技大学", "level": "985", "type": "理工"},
    {"name": "重庆大学", "level": "985", "type": "综合"},
    {"name": "西安交通大学", "level": "985", "type": "综合"},
    {"name": "西北工业大学", "level": "985", "type": "理工"},
    {"name": "兰州大学", "level": "985", "type": "综合"},
    {"name": "国防科技大学", "level": "985", "type": "军事"},
    {"name": "西北农林科技大学", "level": "985", "type": "农林"},
    {"name": "北京交通大学", "level": "211", "type": "理工"},
    {"name": "北京工业大学", "level": "211", "type": "理工"},
    {"name": "北京科技大学", "level": "211", "type": "理工"},
    {"name": "北京化工大学", "level": "211", "type": "理工"},
    {"name": "北京邮电大学", "level": "211", "type": "理工"},
    {"name": "北京林业大学", "level": "211", "type": "农林"},
    {"name": "北京中医药大学", "level": "211", "type": "医药"},
    {"name": "北京外国语大学", "level": "211", "type": "语言"},
    {"name": "中国传媒大学", "level": "211", "type": "艺术"},
    {"name": "中央财经大学", "level": "211", "type": "财经"},
    {"name": "对外经济贸易大学", "level": "211", "type": "财经"},
    {"name": "中国政法大学", "level": "211", "type": "政法"},
    {"name": "华北电力大学", "level": "211", "type": "理工"},
    {"name": "河北工业大学", "level": "211", "type": "理工"},
    {"name": "太原理工大学", "level": "211", "type": "理工"},
    {"name": "内蒙古大学", "level": "211", "type": "综合"},
    {"name": "辽宁大学", "level": "211", "type": "综合"},
    {"name": "大连海事大学", "level": "211", "type": "理工"},
    {"name": "延边大学", "level": "211", "type": "综合"},
    {"name": "东北师范大学", "level": "211", "type": "师范"},
    {"name": "哈尔滨工程大学", "level": "211", "type": "理工"},
    {"name": "东北林业大学", "level": "211", "type": "农林"},
    {"name": "华东理工大学", "level": "211", "type": "理工"},
    {"name": "东华大学", "level": "211", "type": "理工"},
    {"name": "上海外国语大学", "level": "211", "type": "语言"},
    {"name": "上海财经大学", "level": "211", "type": "财经"},
    {"name": "上海大学", "level": "211", "type": "综合"},
    {"name": "苏州大学", "level": "211", "type": "综合"},
    {"name": "南京航空航天大学", "level": "211", "type": "理工"},
    {"name": "南京理工大学", "level": "211", "type": "理工"},
    {"name": "中国矿业大学", "level": "211", "type": "理工"},
    {"name": "河海大学", "level": "211", "type": "理工"},
    {"name": "江南大学", "level": "211", "type": "综合"},
    {"name": "南京农业大学", "level": "211", "type": "农林"},
    {"name": "中国药科大学", "level": "211", "type": "医药"},
    {"name": "南京师范大学", "level": "211", "type": "师范"},
    {"name": "安徽大学", "level": "211", "type": "综合"},
    {"name": "合肥工业大学", "level": "211", "type": "理工"},
    {"name": "福州大学", "level": "211", "type": "综合"},
    {"name": "南昌大学", "level": "211", "type": "综合"},
    {"name": "郑州大学", "level": "211", "type": "综合"},
    {"name": "中国地质大学（武汉）", "level": "211", "type": "理工"},
    {"name": "武汉理工大学", "level": "211", "type": "理工"},
    {"name": "华中农业大学", "level": "211", "type": "农林"},
    {"name": "华中师范大学", "level": "211", "type": "师范"},
    {"name": "中南财经政法大学", "level": "211", "type": "财经"},
    {"name": "湖南师范大学", "level": "211", "type": "师范"},
    {"name": "暨南大学", "level": "211", "type": "综合"},
    {"name": "华南师范大学", "level": "211", "type": "师范"},
    {"name": "广西大学", "level": "211", "type": "综合"},
    {"name": "海南大学", "level": "211", "type": "综合"},
    {"name": "西南交通大学", "level": "211", "type": "理工"},
    {"name": "四川农业大学", "level": "211", "type": "农林"},
    {"name": "西南大学", "level": "211", "type": "综合"},
    {"name": "西南财经大学", "level": "211", "type": "财经"},
    {"name": "贵州大学", "level": "211", "type": "综合"},
    {"name": "云南大学", "level": "211", "type": "综合"},
    {"name": "西藏大学", "level": "211", "type": "综合"},
    {"name": "西北大学", "level": "211", "type": "综合"},
    {"name": "西安电子科技大学", "level": "211", "type": "理工"},
    {"name": "长安大学", "level": "211", "type": "理工"},
    {"name": "陕西师范大学", "level": "211", "type": "师范"},
    {"name": "青海大学", "level": "211", "type": "综合"},
    {"name": "宁夏大学", "level": "211", "type": "综合"},
    {"name": "新疆大学", "level": "211", "type": "综合"},
    {"name": "石河子大学", "level": "211", "type": "综合"},
    {"name": "中国矿业大学（北京）", "level": "211", "type": "理工"},
    {"name": "中国石油大学（北京）", "level": "211", "type": "理工"},
    {"name": "中国地质大学（北京）", "level": "211", "type": "理工"},
]

for item in SEED_LEVEL_TYPE:
    LEVEL_FROM_SEED[item["name"]] = item["level"]
    TYPE_FROM_SEED[item["name"]] = item["type"]

KNOWN_LISTIDS = [10000101, 10000102, 10000103, 10000122, 10000121]


class UniversityCollector(BaseCollector):
    name = "university_collector"
    source_url = MOE_API
    table_name = "universities"
    frequency = "yearly"

    def _parse_tr(self, tr_html: str) -> dict | None:
        cells = re.findall(r'<td[^>]*>(.*?)</td>', tr_html, re.DOTALL)
        if len(cells) < 4:
            return None
        cells = [re.sub(r'<[^>]+>', '', c).strip() for c in cells]
        name = cells[1]
        if not name or name == "学校名称":
            return None
        return {
            "name": name,
            "code": cells[2] if len(cells) > 2 else "",
            "governing_body": cells[3] if len(cells) > 3 else "",
            "province": cells[4] if len(cells) > 4 else "",
        }

    def _fetch_page(self, listid: int) -> list[dict]:
        all_records: list[dict] = []
        resp = self.safe_get(f"{MOE_API}?listid={listid}")
        if len(resp.text) < 100:
            return all_records
        rows = re.findall(r'<tr[^>]*>(.*?)</tr>', resp.text, re.DOTALL)
        for row_html in rows:
            rec = self._parse_tr(row_html)
            if rec:
                rec["source"] = f"moe_api_listid_{listid}"
                all_records.append(rec)
        return all_records

    def fetch(self) -> list[dict]:
        logger.info(f"[{self.name}] 从教育部 API 获取高校名单...")
        seen: set[str] = set()
        all_records: list[dict] = []

        for listid in KNOWN_LISTIDS:
            try:
                records = self._fetch_page(listid)
                for r in records:
                    if r["name"] not in seen:
                        seen.add(r["name"])
                        all_records.append(r)
            except Exception as e:
                logger.warning(f"  listid {listid} 失败: {e}")

        logger.info(f"[{self.name}] MOE API 获取到 {len(all_records)} 所高校")
        return all_records

    def parse(self, raw_data: list[dict]) -> list[dict]:
        results: list[dict] = []
        seen: set[str] = set()

        for rec in raw_data:
            name = rec["name"]
            if name in seen:
                continue
            seen.add(name)

            province = rec.get("province", "")
            results.append({
                "name": name,
                "province": province,
                "city": province,
                "level": LEVEL_FROM_SEED.get(name, "regular"),
                "type": TYPE_FROM_SEED.get(name),
                "governing_body": rec.get("governing_body"),
            })

        logger.info(f"[{self.name}] 去重后 {len(results)} 所高校")
        return results

    def save(self, records: list[dict]) -> int:
        count = 0
        for rec in records:
            existing = self.db.query(University).filter(
                University.name == rec["name"]
            ).first()
            if existing:
                for field in ("province", "city", "governing_body"):
                    new_val = rec.get(field)
                    if new_val and getattr(existing, field) != new_val:
                        setattr(existing, field, new_val)
                if rec.get("level") and rec["level"] != "regular":
                    if existing.level != rec["level"]:
                        existing.level = rec["level"]
            else:
                uni = University(
                    name=rec["name"],
                    province=rec.get("province", ""),
                    city=rec.get("city", rec.get("province", "")),
                    level=rec.get("level", "regular"),
                    type=rec.get("type"),
                    governing_body=rec.get("governing_body"),
                )
                self.db.add(uni)
            count += 1
        self.db.commit()
        logger.info(f"[{self.name}] 入库 {count} 条记录")
        return count


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    collector = UniversityCollector()
    report = collector.run()
    print(report)
