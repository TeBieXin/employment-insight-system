# crawler/spiders/boss_spider.py
import scrapy
from scrapy import Request
import json


class BossSpider(scrapy.Spider):
    name = "boss"
    allowed_domains = ["zhipin.com"]

    custom_settings = {
        'DOWNLOAD_DELAY': 20,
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

        self.max_pages = 5  # 减少到5页

        self.logger.info(f"✓ BOSS直聘爬虫初始化")
        self.logger.info(f"  关键词: {self.keywords}")
        self.logger.info(f"  城市: {self.cities}")
        self.logger.info(f"  最大页数: {self.max_pages}")

    def start_requests(self):
        """生成初始请求"""
        from settings import CITY_CODE_MAP

        for keyword in self.keywords:
            for city in self.cities:
                city_code = CITY_CODE_MAP.get("boss", {}).get(city)
                if not city_code:
                    self.logger.warning(f"未找到城市编码: {city}")
                    continue

                for page in range(1, self.max_pages + 1):
                    url = "https://www.zhipin.com/wapi/zpgeek/search/joblist.json"
                    params = {
                        'scene': 1,
                        'query': keyword,
                        'city': city_code,
                        'experience': '',
                        'payType': '',
                        'partTime': '',
                        'degree': '',
                        'industry': '',
                        'scale': '',
                        'stage': '',
                        'position': '',
                        'jobType': '',
                        'salary': '',
                        'multiBusinessDistrict': '',
                        'multiSubway': '',
                        'page': page,
                        'pageSize': 30,
                    }

                    # 构建完整URL
                    param_str = '&'.join([f"{k}={v}" for k, v in params.items()])
                    full_url = f"{url}?{param_str}"

                    self.logger.info(f"📤 [{city}][{keyword}] 第{page}页")

                    yield Request(
                        url=full_url,
                        callback=self.parse,
                        method='GET',
                        dont_filter=True,
                        headers={
                            'Referer': f'https://www.zhipin.com/web/geek/job?query={keyword}&city={city_code}',
                        },
                        meta={
                            'keyword': keyword,
                            'city': city,
                            'city_code': city_code,
                            'page': page,
                        }
                    )

    def parse(self, response):
        """解析职位列表"""
        keyword = response.meta['keyword']
        city = response.meta['city']
        page = response.meta['page']

        try:
            data = json.loads(response.text)

            # 检查响应状态
            if data.get('code') != 0:
                message = data.get('message', '未知错误')
                self.logger.warning(f"⚠️  [{city}][{keyword}] 第{page}页 - API返回: {message}")
                return

            # 获取职位列表
            job_list = data.get('zpData', {}).get('jobList', [])

            if not job_list:
                self.logger.info(f"ℹ️  [{city}][{keyword}] 第{page}页 - 没有更多数据")
                return

            self.logger.info(f"✓ [{city}][{keyword}] 第{page}页 - 获取到 {len(job_list)} 条职位")

            # 解析每个职位
            for job in job_list:
                item = {
                    'platform': 'boss',
                    'job_title': job.get('jobName'),
                    'company_name': job.get('brandName'),
                    'salary': job.get('salaryDesc'),
                    'city': city,
                    'experience': job.get('jobExperience'),
                    'education': job.get('jobDegree'),
                    'job_type': job.get('jobType'),
                    'company_size': job.get('brandScaleName'),
                    'company_industry': job.get('brandIndustry'),
                    'welfare': ','.join(job.get('skills', [])),
                    'keyword': keyword,
                }

                yield item

        except json.JSONDecodeError as e:
            self.logger.error(f"❌ [{city}][{keyword}] 第{page}页 - JSON解析失败: {e}")
            self.logger.debug(f"响应内容: {response.text[:500]}")
        except Exception as e:
            self.logger.error(f"❌ [{city}][{keyword}] 第{page}页 - 解析失败: {e}", exc_info=True)