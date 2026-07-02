# crawler/spiders/zhilian_spider.py
import scrapy
from scrapy import Request
import json


class ZhilianSpider(scrapy.Spider):
    name = "zhilian"
    allowed_domains = ["zhaopin.com"]

    custom_settings = {
        'DOWNLOAD_DELAY': 15,
        'CONCURRENT_REQUESTS': 1,
    }

    def __init__(self, keywords=None, cities=None, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ✅ 修复: 处理字符串或列表
        if isinstance(keywords, str):
            self.keywords = keywords.split(",")
        elif isinstance(keywords, list):
            self.keywords = keywords
        else:
            self.keywords = ["Java开发", "Python开发"]

        if isinstance(cities, str):
            self.cities = cities.split(",")
        elif isinstance(cities, list):
            self.cities = cities
        else:
            self.cities = ["北京", "上海"]

        self.max_pages = 5

        self.logger.info(f"✓ 智联招聘爬虫初始化")
        self.logger.info(f"  关键词: {self.keywords}")
        self.logger.info(f"  城市: {self.cities}")
        self.logger.info(f"  最大页数: {self.max_pages}")

    def start_requests(self):
        """生成初始请求"""
        from settings import CITY_CODE_MAP

        for keyword in self.keywords:
            for city in self.cities:
                city_code = CITY_CODE_MAP.get("zhilian", {}).get(city)
                if not city_code:
                    self.logger.warning(f"未找到城市编码: {city}")
                    continue

                for page in range(self.max_pages):
                    start = page * 60
                    url = f"https://fe-api.zhaopin.com/c/i/sou"
                    params = {
                        'pageSize': 60,
                        'cityId': city_code,
                        'kw': keyword,
                        'start': start,
                    }

                    param_str = '&'.join([f"{k}={v}" for k, v in params.items()])
                    full_url = f"{url}?{param_str}"

                    self.logger.info(f"📤 [{city}][{keyword}] start={start}")

                    yield Request(
                        url=full_url,
                        callback=self.parse,
                        method='GET',
                        dont_filter=True,
                        headers={
                            'Referer': 'https://sou.zhaopin.com/',
                        },
                        meta={
                            'keyword': keyword,
                            'city': city,
                            'start': start,
                        }
                    )

    def parse(self, response):
        """解析职位列表"""
        keyword = response.meta['keyword']
        city = response.meta['city']
        start = response.meta['start']

        try:
            data = json.loads(response.text)

            # 检查响应
            if data.get('code') != 200:
                message = data.get('message', '未知错误')
                self.logger.warning(f"⚠️  [{city}][{keyword}] start={start} - API返回: {message}")
                return

            job_list = data.get('data', {}).get('results', [])

            if not job_list:
                self.logger.info(f"ℹ️  [{city}][{keyword}] start={start} - 没有更多数据")
                return

            self.logger.info(f"✓ [{city}][{keyword}] start={start} - 获取到 {len(job_list)} 条职位")

            for job in job_list:
                item = {
                    'platform': 'zhilian',
                    'job_title': job.get('jobName'),
                    'company_name': job.get('companyName'),
                    'salary': job.get('salary'),
                    'city': city,
                    'experience': job.get('workingExp'),
                    'education': job.get('education'),
                    'job_type': job.get('jobType'),
                    'company_size': job.get('companySize'),
                    'company_industry': job.get('industryName'),
                    'welfare': job.get('welfare'),
                    'keyword': keyword,
                }

                yield item

        except json.JSONDecodeError as e:
            self.logger.error(f"❌ [{city}][{keyword}] start={start} - JSON解析失败: {e}")
            self.logger.debug(f"响应内容: {response.text[:500]}")
        except Exception as e:
            self.logger.error(f"❌ [{city}][{keyword}] start={start} - 解析失败: {e}", exc_info=True)