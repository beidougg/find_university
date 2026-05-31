import logging
import re

from src.collectors.base import BaseCollector
from src.models.university import University
from src.models.ranking import Ranking

logger = logging.getLogger(__name__)

SHANGHAI_RANKING_URL = "https://www.shanghairanking.cn/rankings/bcur/2025"

SEED_RANKINGS_2024: list[tuple[int, str]] = [
    (1, "清华大学"), (2, "北京大学"), (3, "浙江大学"), (4, "上海交通大学"),
    (5, "复旦大学"), (6, "南京大学"), (7, "中国科学技术大学"), (8, "华中科技大学"),
    (9, "武汉大学"), (10, "西安交通大学"), (11, "中山大学"), (12, "北京航空航天大学"),
    (13, "东南大学"), (14, "北京理工大学"), (15, "四川大学"), (16, "哈尔滨工业大学"),
    (17, "同济大学"), (18, "中国人民大学"), (19, "北京师范大学"), (20, "天津大学"),
    (21, "南开大学"), (22, "山东大学"), (23, "西北工业大学"), (24, "厦门大学"),
    (25, "中南大学"), (26, "吉林大学"), (27, "中国农业大学"), (28, "大连理工大学"),
    (29, "华东师范大学"), (30, "华南理工大学"), (31, "电子科技大学"), (32, "湖南大学"),
    (33, "重庆大学"), (34, "南方科技大学"), (35, "北京科技大学"), (36, "南京航空航天大学"),
    (37, "南京理工大学"), (38, "兰州大学"), (39, "东北大学"), (40, "西安电子科技大学"),
    (41, "北京交通大学"), (42, "中国海洋大学"), (43, "上海大学"), (44, "苏州大学"),
    (45, "武汉理工大学"), (46, "中国石油大学（北京）"), (47, "华东理工大学"),
    (48, "郑州大学"), (49, "南京农业大学"), (50, "暨南大学"),
]

YEAR = 2024


class RankingCollector(BaseCollector):
    name = "ranking_collector"
    source_url = SHANGHAI_RANKING_URL
    table_name = "rankings"
    frequency = "yearly"

    def fetch(self) -> list[dict]:
        logger.info(f"[{self.name}] 尝试从软科官网获取排名...")
        records: list[dict] = []

        try:
            resp = self.safe_get(SHANGHAI_RANKING_URL)
            html = resp.text
            json_matches = re.findall(
                r'"rank"\s*:\s*(\d+)[^}]*"univNameCn"\s*:\s*"([^"]+)"',
                html
            )
            if json_matches:
                for rank_str, name in json_matches:
                    records.append({
                        "rank": int(rank_str),
                        "name": name,
                        "year": YEAR,
                        "source": "soft_science_web",
                    })
                logger.info(f"[{self.name}] 从HTML提取到 {len(records)} 条排名")
                return records
        except Exception as e:
            logger.warning(f"[{self.name}] HTML提取失败: {e}")

        logger.info(f"[{self.name}] 使用种子排名数据 ({len(SEED_RANKINGS_2024)} 条)")
        for rank, name in SEED_RANKINGS_2024:
            records.append({
                "rank": rank,
                "name": name,
                "year": YEAR,
                "source": "soft_science_seed",
            })
        return records

    def parse(self, raw_data: list[dict]) -> list[dict]:
        return raw_data

    def save(self, records: list[dict]) -> int:
        count = 0
        for rec in records:
            uni = self.db.query(University).filter(
                University.name == rec["name"]
            ).first()
            if not uni:
                uni = self.db.query(University).filter(
                    University.name.like(f"%{rec['name']}%")
                ).first()
            if not uni:
                logger.debug(f"  未匹配大学: {rec['name']}")
                continue

            existing = self.db.query(Ranking).filter(
                Ranking.university_id == uni.id,
                Ranking.year == rec["year"],
                Ranking.source == "soft_science",
            ).first()

            if existing:
                if existing.total_rank != rec["rank"]:
                    existing.total_rank = rec["rank"]
            else:
                self.db.add(Ranking(
                    university_id=uni.id,
                    year=rec["year"],
                    source="soft_science",
                    total_rank=rec["rank"],
                ))
            count += 1

        self.db.commit()
        logger.info(f"[{self.name}] 入库 {count} 条排名记录")
        return count


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    collector = RankingCollector()
    report = collector.run()
    print(report)
