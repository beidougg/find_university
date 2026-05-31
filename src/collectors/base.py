import time
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, TypedDict

import requests
from sqlalchemy.orm import Session

from src.db.connection import SessionLocal
from src.models.data_source import DataSource

logger = logging.getLogger(__name__)


class CollectorReport(TypedDict):
    collector: str
    status: str
    records: int
    error: str | None
    elapsed: str


class BaseCollector(ABC):
    name: str = "base"
    source_url: str = ""
    frequency: str = "on_demand"
    table_name: str = ""
    delay_seconds: float = 3.0
    max_retries: int = 3
    timeout: int = 30

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        })
        self.db: Session = SessionLocal()

    @abstractmethod
    def fetch(self) -> Any: ...

    @abstractmethod
    def parse(self, raw_data: Any) -> list[dict]: ...

    @abstractmethod
    def save(self, records: list[dict]) -> int: ...

    def safe_get(self, url: str, **kwargs) -> requests.Response:
        for attempt in range(self.max_retries):
            try:
                time.sleep(self.delay_seconds)
                resp = self.session.get(url, timeout=self.timeout, **kwargs)
                resp.raise_for_status()
                if attempt > 0:
                    logger.info(f"[{self.name}] 第 {attempt + 1} 次重试成功")
                return resp
            except requests.RequestException as e:
                logger.warning(f"[{self.name}] 第 {attempt + 1} 次请求失败: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(5 * (attempt + 1))
        raise RuntimeError(f"[{self.name}] 请求 {url} 失败，已重试 {self.max_retries} 次")

    def _log_collection(self, status: str, count: int, error: str | None = None):
        ds = DataSource(
            table_name=self.table_name,
            source_url=self.source_url,
            records_count=count,
            status=status,
            error_message=error,
            collected_at=datetime.now(),
        )
        try:
            self.db.add(ds)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            logger.error(f"[{self.name}] 记录采集日志失败: {e}")

    def run(self) -> CollectorReport:
        logger.info(f"[{self.name}] 开始采集...")
        start = time.time()
        report: CollectorReport = {
            "collector": self.name,
            "status": "unknown",
            "records": 0,
            "error": None,
            "elapsed": "",
        }

        try:
            raw = self.fetch()
            records = self.parse(raw)
            count = self.save(records)
            self._log_collection("success", count)
            report["status"] = "success"
            report["records"] = count
        except Exception as e:
            logger.error(f"[{self.name}] 采集失败: {e}", exc_info=True)
            self._log_collection("failed", 0, str(e))
            report["status"] = "failed"
            report["error"] = str(e)
        finally:
            self.db.close()
            self.session.close()
            elapsed = time.time() - start
            report["elapsed"] = f"{elapsed:.1f}s"
            logger.info(f"[{self.name}] 采集完成: {report}")
        return report
