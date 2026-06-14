"""统一采集入口

用法:
  python scripts/run_collector.py                    # 运行全部
  python scripts/run_collector.py --source university # 只采集大学
  python scripts/run_collector.py --source ranking    # 只采集排名
  python scripts/run_collector.py --source major      # 只采集专业
  python scripts/run_collector.py --source employment # 只采集就业数据
"""
import sys
import os
import logging

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("run_collector")

COLLECTORS = {
    "university": "src.collectors.university_collector",
    "major": "src.collectors.major_collector",
    "ranking": "src.collectors.ranking_collector",
    "employment": "src.collectors.employment_collector",
}


def run_collector(name: str) -> dict:
    import importlib
    module = importlib.import_module(COLLECTORS[name])
    # 找到 Collector 类
    klass = None
    for attr_name in dir(module):
        attr = getattr(module, attr_name)
        if isinstance(attr, type) and attr_name.endswith("Collector") and attr_name != "BaseCollector":
            klass = attr
            break
    if not klass:
        raise RuntimeError(f"找不到 {name} 的 Collector 类")
    collector = klass()
    return collector.run()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run data collectors")
    parser.add_argument("--source", choices=["all", "university", "major", "ranking", "employment"],
                       default="all", help="采集器名称")
    args = parser.parse_args()

    if args.source == "all":
        sources = list(COLLECTORS.keys())
    else:
        sources = [args.source]

    results = {}
    for src in sources:
        print(f"\n{'='*60}")
        print(f"  运行采集器: {src}")
        print(f"{'='*60}")
        results[src] = run_collector(src)
        print(f"  结果: {results[src]}")

    print(f"\n{'='*60}")
    print("  采集汇总")
    print(f"{'='*60}")
    for name, report in results.items():
        status = "✅" if report["status"] == "success" else "❌"
        print(f"  {status} {name:15s} {report['records']:5d} 条  ({report['elapsed']})")
