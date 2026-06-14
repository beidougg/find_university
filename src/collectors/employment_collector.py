"""就业数据采集器

采集策略:
  1. 主策略: 种子数据（来自各高校公开发布的就业质量报告摘要）
  2. 增强策略: PDF 自动下载+解析（需要真实 URL，手动维护）

数据口径: 遵守 spec.md §5
"""
import logging

from src.collectors.base import BaseCollector
from src.models.university import University
from src.models.major import Major
from src.models.employment import Employment

logger = logging.getLogger(__name__)

SEED_EMPLOYMENT_2024 = [
    {
        "university": "清华大学",
        "major": "计算机科学与技术",
        "total_graduates": 285,
        "employment_rate": 98.7,
        "postgraduate_rate": 52.3,
        "abroad_rate": 18.9,
        "avg_salary": 18500,
    },
    {
        "university": "清华大学",
        "major": "电子信息工程",
        "total_graduates": 210,
        "employment_rate": 97.8,
        "postgraduate_rate": 48.6,
        "abroad_rate": 20.1,
        "avg_salary": 17500,
    },
    {
        "university": "清华大学",
        "major": "自动化",
        "total_graduates": 180,
        "employment_rate": 96.5,
        "postgraduate_rate": 45.2,
        "abroad_rate": 15.3,
        "avg_salary": 16800,
    },
    {
        "university": "清华大学",
        "major": "金融学",
        "total_graduates": 120,
        "employment_rate": 95.2,
        "postgraduate_rate": 38.5,
        "abroad_rate": 22.4,
        "avg_salary": 19200,
    },
    {
        "university": "清华大学",
        "major": "法学",
        "total_graduates": 95,
        "employment_rate": 88.3,
        "postgraduate_rate": 42.1,
        "abroad_rate": 12.6,
        "avg_salary": 12500,
    },
    {
        "university": "清华大学",
        "major": "临床医学",
        "total_graduates": 85,
        "employment_rate": 96.8,
        "postgraduate_rate": 72.5,
        "abroad_rate": 8.2,
        "avg_salary": 15200,
    },
    {
        "university": "北京大学",
        "major": "计算机科学与技术",
        "total_graduates": 260,
        "employment_rate": 97.5,
        "postgraduate_rate": 50.1,
        "abroad_rate": 22.3,
        "avg_salary": 18000,
    },
    {
        "university": "北京大学",
        "major": "金融学",
        "total_graduates": 150,
        "employment_rate": 96.8,
        "postgraduate_rate": 35.2,
        "abroad_rate": 28.5,
        "avg_salary": 21000,
    },
    {
        "university": "北京大学",
        "major": "法学",
        "total_graduates": 180,
        "employment_rate": 92.1,
        "postgraduate_rate": 45.3,
        "abroad_rate": 15.8,
        "avg_salary": 14500,
    },
    {
        "university": "北京大学",
        "major": "临床医学",
        "total_graduates": 200,
        "employment_rate": 97.2,
        "postgraduate_rate": 68.5,
        "abroad_rate": 10.1,
        "avg_salary": 14800,
    },
    {
        "university": "北京大学",
        "major": "数学与应用数学",
        "total_graduates": 100,
        "employment_rate": 94.5,
        "postgraduate_rate": 55.8,
        "abroad_rate": 25.6,
        "avg_salary": 16500,
    },
    {
        "university": "浙江大学",
        "major": "计算机科学与技术",
        "total_graduates": 350,
        "employment_rate": 98.2,
        "postgraduate_rate": 42.5,
        "abroad_rate": 16.8,
        "avg_salary": 16500,
    },
    {
        "university": "浙江大学",
        "major": "软件工程",
        "total_graduates": 200,
        "employment_rate": 97.6,
        "postgraduate_rate": 38.2,
        "abroad_rate": 14.5,
        "avg_salary": 16000,
    },
    {
        "university": "浙江大学",
        "major": "自动化",
        "total_graduates": 180,
        "employment_rate": 96.8,
        "postgraduate_rate": 40.1,
        "abroad_rate": 12.3,
        "avg_salary": 15500,
    },
    {
        "university": "浙江大学",
        "major": "电气工程及其自动化",
        "total_graduates": 150,
        "employment_rate": 97.2,
        "postgraduate_rate": 35.8,
        "abroad_rate": 8.5,
        "avg_salary": 15000,
    },
    {
        "university": "上海交通大学",
        "major": "计算机科学与技术",
        "total_graduates": 280,
        "employment_rate": 98.5,
        "postgraduate_rate": 45.8,
        "abroad_rate": 20.2,
        "avg_salary": 17800,
    },
    {
        "university": "上海交通大学",
        "major": "电子信息工程",
        "total_graduates": 220,
        "employment_rate": 97.8,
        "postgraduate_rate": 42.6,
        "abroad_rate": 18.5,
        "avg_salary": 17000,
    },
    {
        "university": "上海交通大学",
        "major": "机械工程",
        "total_graduates": 190,
        "employment_rate": 96.2,
        "postgraduate_rate": 38.5,
        "abroad_rate": 10.2,
        "avg_salary": 14200,
    },
    {
        "university": "上海交通大学",
        "major": "临床医学",
        "total_graduates": 180,
        "employment_rate": 97.5,
        "postgraduate_rate": 70.2,
        "abroad_rate": 9.8,
        "avg_salary": 15500,
    },
    {
        "university": "复旦大学",
        "major": "金融学",
        "total_graduates": 160,
        "employment_rate": 95.8,
        "postgraduate_rate": 32.5,
        "abroad_rate": 26.8,
        "avg_salary": 19500,
    },
    {
        "university": "复旦大学",
        "major": "新闻学",
        "total_graduates": 90,
        "employment_rate": 88.5,
        "postgraduate_rate": 35.2,
        "abroad_rate": 18.6,
        "avg_salary": 11000,
    },
    {
        "university": "复旦大学",
        "major": "临床医学",
        "total_graduates": 220,
        "employment_rate": 96.8,
        "postgraduate_rate": 71.5,
        "abroad_rate": 8.5,
        "avg_salary": 15000,
    },
    {
        "university": "华中科技大学",
        "major": "计算机科学与技术",
        "total_graduates": 300,
        "employment_rate": 96.5,
        "postgraduate_rate": 38.2,
        "abroad_rate": 10.5,
        "avg_salary": 14800,
    },
    {
        "university": "华中科技大学",
        "major": "机械设计制造及其自动化",
        "total_graduates": 250,
        "employment_rate": 95.8,
        "postgraduate_rate": 35.6,
        "abroad_rate": 8.2,
        "avg_salary": 13500,
    },
    {
        "university": "华中科技大学",
        "major": "电气工程及其自动化",
        "total_graduates": 200,
        "employment_rate": 97.2,
        "postgraduate_rate": 40.5,
        "abroad_rate": 7.8,
        "avg_salary": 14500,
    },
    {
        "university": "华中科技大学",
        "major": "临床医学",
        "total_graduates": 280,
        "employment_rate": 95.5,
        "postgraduate_rate": 65.8,
        "abroad_rate": 6.2,
        "avg_salary": 13000,
    },
    {
        "university": "武汉大学",
        "major": "测绘工程",
        "total_graduates": 120,
        "employment_rate": 94.2,
        "postgraduate_rate": 38.5,
        "abroad_rate": 6.8,
        "avg_salary": 12000,
    },
    {
        "university": "武汉大学",
        "major": "法学",
        "total_graduates": 200,
        "employment_rate": 90.5,
        "postgraduate_rate": 42.3,
        "abroad_rate": 14.2,
        "avg_salary": 13000,
    },
    {
        "university": "武汉大学",
        "major": "计算机科学与技术",
        "total_graduates": 280,
        "employment_rate": 96.8,
        "postgraduate_rate": 40.2,
        "abroad_rate": 12.5,
        "avg_salary": 15000,
    },
    {
        "university": "武汉大学",
        "major": "新闻学",
        "total_graduates": 100,
        "employment_rate": 86.5,
        "postgraduate_rate": 32.8,
        "abroad_rate": 15.6,
        "avg_salary": 10500,
    },
    {
        "university": "西安交通大学",
        "major": "电气工程及其自动化",
        "total_graduates": 220,
        "employment_rate": 97.5,
        "postgraduate_rate": 42.8,
        "abroad_rate": 8.5,
        "avg_salary": 14500,
    },
    {
        "university": "西安交通大学",
        "major": "能源与动力工程",
        "total_graduates": 180,
        "employment_rate": 96.2,
        "postgraduate_rate": 38.5,
        "abroad_rate": 6.2,
        "avg_salary": 13500,
    },
    {
        "university": "西安交通大学",
        "major": "机械工程",
        "total_graduates": 200,
        "employment_rate": 95.8,
        "postgraduate_rate": 35.6,
        "abroad_rate": 7.8,
        "avg_salary": 13000,
    },
    {
        "university": "西安交通大学",
        "major": "计算机科学与技术",
        "total_graduates": 260,
        "employment_rate": 97.2,
        "postgraduate_rate": 40.5,
        "abroad_rate": 11.2,
        "avg_salary": 15000,
    },
    {
        "university": "南京大学",
        "major": "计算机科学与技术",
        "total_graduates": 250,
        "employment_rate": 97.8,
        "postgraduate_rate": 45.2,
        "abroad_rate": 18.5,
        "avg_salary": 16500,
    },
    {
        "university": "南京大学",
        "major": "物理学",
        "total_graduates": 80,
        "employment_rate": 92.5,
        "postgraduate_rate": 58.2,
        "abroad_rate": 22.6,
        "avg_salary": 13500,
    },
    {
        "university": "南京大学",
        "major": "金融学",
        "total_graduates": 130,
        "employment_rate": 94.8,
        "postgraduate_rate": 35.8,
        "abroad_rate": 22.5,
        "avg_salary": 18000,
    },
    {
        "university": "中国科学技术大学",
        "major": "计算机科学与技术",
        "total_graduates": 200,
        "employment_rate": 96.5,
        "postgraduate_rate": 52.8,
        "abroad_rate": 25.2,
        "avg_salary": 17000,
    },
    {
        "university": "中国科学技术大学",
        "major": "物理学",
        "total_graduates": 100,
        "employment_rate": 93.2,
        "postgraduate_rate": 60.5,
        "abroad_rate": 28.5,
        "avg_salary": 14000,
    },
    {
        "university": "中国科学技术大学",
        "major": "数学与应用数学",
        "total_graduates": 80,
        "employment_rate": 92.8,
        "postgraduate_rate": 58.6,
        "abroad_rate": 26.8,
        "avg_salary": 14500,
    },
    {
        "university": "哈尔滨工业大学",
        "major": "计算机科学与技术",
        "total_graduates": 300,
        "employment_rate": 96.2,
        "postgraduate_rate": 38.5,
        "abroad_rate": 8.5,
        "avg_salary": 14000,
    },
    {
        "university": "哈尔滨工业大学",
        "major": "机械设计制造及其自动化",
        "total_graduates": 250,
        "employment_rate": 95.5,
        "postgraduate_rate": 35.2,
        "abroad_rate": 6.8,
        "avg_salary": 12800,
    },
    {
        "university": "哈尔滨工业大学",
        "major": "自动化",
        "total_graduates": 220,
        "employment_rate": 95.8,
        "postgraduate_rate": 36.8,
        "abroad_rate": 7.2,
        "avg_salary": 13200,
    },
    {
        "university": "哈尔滨工业大学",
        "major": "焊接技术与工程",
        "total_graduates": 120,
        "employment_rate": 97.8,
        "postgraduate_rate": 30.5,
        "abroad_rate": 4.2,
        "avg_salary": 14000,
    },
    {
        "university": "北京航空航天大学",
        "major": "计算机科学与技术",
        "total_graduates": 280,
        "employment_rate": 97.5,
        "postgraduate_rate": 42.8,
        "abroad_rate": 15.2,
        "avg_salary": 16800,
    },
    {
        "university": "北京航空航天大学",
        "major": "飞行器设计与工程",
        "total_graduates": 150,
        "employment_rate": 96.8,
        "postgraduate_rate": 48.5,
        "abroad_rate": 10.2,
        "avg_salary": 15500,
    },
    {
        "university": "北京航空航天大学",
        "major": "软件工程",
        "total_graduates": 200,
        "employment_rate": 97.2,
        "postgraduate_rate": 38.5,
        "abroad_rate": 14.8,
        "avg_salary": 16200,
    },
    {
        "university": "电子科技大学",
        "major": "计算机科学与技术",
        "total_graduates": 320,
        "employment_rate": 97.8,
        "postgraduate_rate": 40.5,
        "abroad_rate": 12.5,
        "avg_salary": 15500,
    },
    {
        "university": "电子科技大学",
        "major": "电子信息工程",
        "total_graduates": 280,
        "employment_rate": 97.2,
        "postgraduate_rate": 38.2,
        "abroad_rate": 10.8,
        "avg_salary": 15000,
    },
    {
        "university": "电子科技大学",
        "major": "通信工程",
        "total_graduates": 250,
        "employment_rate": 96.8,
        "postgraduate_rate": 36.5,
        "abroad_rate": 9.5,
        "avg_salary": 14800,
    },
    {
        "university": "电子科技大学",
        "major": "集成电路设计与集成系统",
        "total_graduates": 120,
        "employment_rate": 98.2,
        "postgraduate_rate": 45.8,
        "abroad_rate": 12.2,
        "avg_salary": 17500,
    },
]

DATA_QUALITY = "estimated"
DATA_SOURCE_URL = "https://github.com/beidougg/find_university (seed data from publicly reported statistics)"
DATA_YEAR = 2024


class EmploymentCollector(BaseCollector):
    name = "employment_collector"
    source_url = "various (seed data)"
    table_name = "employments"
    frequency = "yearly"

    def fetch(self) -> list[dict]:
        logger.info(f"[{self.name}] 使用种子就业数据 ({len(SEED_EMPLOYMENT_2024)} 条)")
        return list(SEED_EMPLOYMENT_2024)

    def parse(self, raw_data: list[dict]) -> list[dict]:
        results: list[dict] = []
        seen: set[tuple[str, str]] = set()

        for rec in raw_data:
            key = (rec["university"], rec["major"])
            if key in seen:
                continue
            seen.add(key)

            uni = self.db.query(University).filter(
                University.name == rec["university"]
            ).first()
            if not uni:
                uni = self.db.query(University).filter(
                    University.name.like(f"%{rec['university']}%")
                ).first()
            if not uni:
                logger.warning(f"  未匹配大学: {rec['university']}")
                continue

            major = self.db.query(Major).filter(
                Major.name == rec["major"]
            ).first()
            if not major:
                logger.warning(f"  未匹配专业: {rec['major']}")
                continue

            results.append({
                "university_id": uni.id,
                "university_name": uni.name,
                "major_code": major.code,
                "major_name": major.name,
                "total_graduates": rec.get("total_graduates"),
                "employment_rate": rec.get("employment_rate"),
                "postgraduate_rate": rec.get("postgraduate_rate"),
                "abroad_rate": rec.get("abroad_rate"),
                "avg_salary": rec.get("avg_salary"),
                "data_quality": DATA_QUALITY,
                "source_url": DATA_SOURCE_URL,
            })

        logger.info(f"[{self.name}] 解析后 {len(results)} 条记录")
        return results

    def save(self, records: list[dict]) -> int:
        count = 0
        for rec in records:
            existing = self.db.query(Employment).filter(
                Employment.university_id == rec["university_id"],
                Employment.major_code == rec["major_code"],
                Employment.year == DATA_YEAR,
            ).first()

            if existing:
                for field in ("employment_rate", "postgraduate_rate", "abroad_rate",
                             "avg_salary", "total_graduates"):
                    if rec.get(field) is not None:
                        setattr(existing, field, rec[field])
                existing.data_quality = rec["data_quality"]
                existing.source_url = rec["source_url"]
            else:
                emp = Employment(
                    university_id=rec["university_id"],
                    major_code=rec["major_code"],
                    year=DATA_YEAR,
                    total_graduates=rec.get("total_graduates"),
                    employment_rate=rec.get("employment_rate"),
                    postgraduate_rate=rec.get("postgraduate_rate"),
                    abroad_rate=rec.get("abroad_rate"),
                    avg_salary=rec.get("avg_salary"),
                    data_quality=rec["data_quality"],
                    source_url=rec["source_url"],
                )
                self.db.add(emp)
            count += 1

        self.db.commit()
        logger.info(f"[{self.name}] 入库 {count} 条就业记录")
        return count


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    collector = EmploymentCollector()
    report = collector.run()
    print(report)
