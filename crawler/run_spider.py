# crawler/run_spider.py
"""
爬虫启动器 - 修复版
"""
import os
import sys
import argparse
import logging
import time
from datetime import datetime

# ⚠️ 重要: 必须在最前面设置路径和环境变量
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# 设置 SCRAPY_SETTINGS_MODULE 环境变量
os.environ.setdefault('SCRAPY_SETTINGS_MODULE', 'settings')

from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

# 导入 settings 模块(全局导入)
import settings as settings_module

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("SpiderRunner")


def get_spider_settings(spider_name):
    """获取针对特定爬虫的配置"""
    settings = get_project_settings()

    # 强制加载配置
    if not settings.get("MYSQL_CONFIG"):
        logger.warning("从 settings.py 手动加载配置...")
        try:
            # 手动设置所有配置
            settings.set("MYSQL_CONFIG", settings_module.MYSQL_CONFIG)
            settings.set("DEFAULT_REQUEST_HEADERS", settings_module.DEFAULT_REQUEST_HEADERS)
            settings.set("DOWNLOADER_MIDDLEWARES", settings_module.DOWNLOADER_MIDDLEWARES)
            settings.set("ITEM_PIPELINES", settings_module.ITEM_PIPELINES)
            settings.set("DOWNLOAD_DELAY", settings_module.DOWNLOAD_DELAY)
            settings.set("CONCURRENT_REQUESTS", settings_module.CONCURRENT_REQUESTS)
            settings.set("RANDOMIZE_DOWNLOAD_DELAY", settings_module.RANDOMIZE_DOWNLOAD_DELAY)
            settings.set("AUTOTHROTTLE_ENABLED", settings_module.AUTOTHROTTLE_ENABLED)
            settings.set("RETRY_ENABLED", settings_module.RETRY_ENABLED)
            settings.set("RETRY_TIMES", settings_module.RETRY_TIMES)

            logger.info("✓ 配置加载成功")
        except Exception as e:
            logger.error(f"配置加载失败: {e}")
            raise

    mysql_conf = settings.get("MYSQL_CONFIG")
    logger.info(f"✓ 数据库配置: {mysql_conf.get('database')}@{mysql_conf.get('host')}")

    # 应用针对特定爬虫的配置
    custom_settings = getattr(settings_module, "SPIDER_CUSTOM_SETTINGS", {})
    if spider_name in custom_settings:
        for key, value in custom_settings[spider_name].items():
            settings.set(key, value)
            logger.info(f"✓ {spider_name} 专属配置: {key}={value}")

    # 确保路径正确
    settings.set("SPIDER_MODULES", ["spiders"])
    settings.set("NEWSPIDER_MODULE", "spiders")

    return settings


def run_spider_sequential(spider_names, **kwargs):
    """
    顺序运行多个爬虫
    """
    from spiders.boss_spider import BossSpider
    from spiders.zhilian_spider import ZhilianSpider
    from spiders.qiancheng_spider import QianchengSpider

    spider_classes = {
        "boss": BossSpider,
        "zhilian": ZhilianSpider,
        "qiancheng": QianchengSpider,
    }

    for i, spider_name in enumerate(spider_names):
        if spider_name not in spider_classes:
            logger.warning(f"跳过未知爬虫: {spider_name}")
            continue

        logger.info(f"\n{'=' * 60}")
        logger.info(f"[{i + 1}/{len(spider_names)}] 开始运行爬虫: {spider_name}")
        logger.info(f"时间: {datetime.now()}")
        logger.info(f"参数: {kwargs}")
        logger.info(f"{'=' * 60}\n")

        try:
            # 每次都创建新的 CrawlerProcess
            settings = get_spider_settings(spider_name)
            process = CrawlerProcess(settings)

            spider_cls = spider_classes[spider_name]
            process.crawl(spider_cls, **kwargs)

            logger.info(f"▶ 启动 {spider_name} 爬虫...")
            process.start()  # 这会阻塞直到爬虫完成

            logger.info(f"\n{'=' * 60}")
            logger.info(f"✓ 爬虫 {spider_name} 运行完成")
            logger.info(f"{'=' * 60}\n")

        except Exception as e:
            logger.error(f"✗ 爬虫 {spider_name} 运行失败: {e}", exc_info=True)

        # 运行完一个爬虫后休息
        if i < len(spider_names) - 1:  # 不是最后一个
            sleep_time = 300  # 5分钟
            logger.info(f"💤 休息 {sleep_time} 秒后继续下一个爬虫...")
            time.sleep(sleep_time)


def run_single_spider(spider_name, **kwargs):
    """运行单个爬虫"""
    from spiders.boss_spider import BossSpider
    from spiders.zhilian_spider import ZhilianSpider
    from spiders.qiancheng_spider import QianchengSpider
    from spiders.qiancheng_selenium import QianchengSeleniumSpider  # 新增
    from spiders.mock_spider import MockSpider

    spider_map = {
        "boss": BossSpider,
        "zhilian": ZhilianSpider,
        "qiancheng": QianchengSpider,
        "qiancheng_selenium": QianchengSeleniumSpider,  # 新增
        "mock": MockSpider,
    }

    if spider_name not in spider_map:
        logger.error(f"未知爬虫: {spider_name}")
        return

    logger.info(f"\n{'=' * 60}")
    logger.info(f"启动爬虫: {spider_name}")
    logger.info(f"时间: {datetime.now()}")
    if kwargs.get('keywords'):
        logger.info(f"关键词: {kwargs['keywords']}")
    if kwargs.get('cities'):
        logger.info(f"城市: {kwargs['cities']}")
    logger.info(f"{'=' * 60}\n")

    try:
        settings = get_spider_settings(spider_name)
        process = CrawlerProcess(settings)

        process.crawl(spider_map[spider_name], **kwargs)

        logger.info(f"▶ 启动爬虫...")
        process.start()

        logger.info(f"\n{'=' * 60}")
        logger.info(f"✓ 爬虫运行完成")
        logger.info(f"{'=' * 60}\n")

    except Exception as e:
        logger.error(f"✗ 爬虫运行失败: {e}", exc_info=True)


def main():
    parser = argparse.ArgumentParser(description="就业数据爬虫启动器")
    parser.add_argument(
        "spider",
        choices=["boss", "zhilian", "qiancheng", "qiancheng_selenium", "mock", "all"],  # 添加 qiancheng_selenium
        help="爬虫名称: boss/zhilian/qiancheng/qiancheng_selenium/mock/all",
    )
    parser.add_argument(
        "-k", "--keywords",
        default=None,
        help="搜索关键词(逗号分隔)",
    )
    parser.add_argument(
        "-c", "--cities",
        default=None,
        help="目标城市(逗号分隔)",
    )
    parser.add_argument(
        "-n", "--count",
        default=100,
        type=int,
        help="模拟数据条数",
    )
    parser.add_argument(
        "--sequential",
        action="store_true",
        help="顺序运行爬虫",
    )

    args = parser.parse_args()

    # 构建参数
    kwargs = {}

    if args.keywords:
        keywords_list = [k.strip() for k in args.keywords.split(',')]
        kwargs["keywords"] = keywords_list
        logger.info(f"关键词列表: {keywords_list}")

    if args.cities:
        cities_list = [c.strip() for c in args.cities.split(',')]
        kwargs["cities"] = cities_list
        logger.info(f"城市列表: {cities_list}")

    if args.spider == "mock":
        kwargs["count"] = args.count

    # 运行爬虫
    if args.spider == "all":
        logger.info("=" * 60)
        logger.info("准备顺序运行所有爬虫")
        logger.info("=" * 60)
        run_spider_sequential(["boss", "zhilian", "qiancheng"], **kwargs)
    else:
        run_single_spider(args.spider, **kwargs)


if __name__ == "__main__":
    main()