# crawler/spiders/qiancheng_spider.py
import scrapy
from scrapy import Request
import json


class QianchengSpider(scrapy.Spider):
    name = "qiancheng"
    allowed_domains = ["51job.com"]

    custom_settings = {
        'DOWNLOAD_DELAY': 10,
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

        self.logger.info(f"✓ 前程无忧爬虫初始化")
        self.logger.info(f"  关键词: {self.keywords}")
        self.logger.info(f"  城市: {self.cities}")
        self.logger.info(f"  最大页数: {self.max_pages}")

    def start_requests(self):
        """生成初始请求"""
        from settings import CITY_CODE_MAP

        for keyword in self.keywords:
            for city in self.cities:
                city_code = CITY_CODE_MAP.get("51job", {}).get(city)
                if not city_code:
                    self.logger.warning(f"未找到城市编码: {city}")
                    continue

                for page in range(1, self.max_pages + 1):
                    url = "https://we.51job.com/api/job/search-pc"

                    self.logger.info(f"📤 [{city}][{keyword}] 第{page}页")

                    yield Request(
                        url=url,
                        callback=self.parse,
                        method='POST',
                        body=json.dumps({
                            "keyword": keyword,
                            "searchType": "2",
                            "function": "",
                            "industry": "",
                            "jobArea": city_code,
                            "jobArea2": "",
                            "landmark": "",
                            "metro": "",
                            "salary": "",
                            "workYear": "",
                            "degree": "",
                            "companyType": "",
                            "companySize": "",
                            "jobType": "",
                            "issueDate": "",
                            "sortType": "0",
                            "pageNum": page,
                            "requestId": "",
                            "pageSize": 50,
                        }),
                        headers={
                            'Content-Type': 'application/json',
                            'Referer': 'https://we.51job.com/',
                        },
                        dont_filter=True,
                        meta={
                            'keyword': keyword,
                            'city': city,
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

            # 检查响应
            status = data.get('status')
            if status != '1':
                message = data.get('message', '未知错误')
                self.logger.warning(f"⚠️  [{city}][{keyword}] 第{page}页 - API返回: {message}")
                return

            job_list = data.get('resultbody', {}).get('job', {}).get('items', [])

            if not job_list:
                self.logger.info(f"ℹ️  [{city}][{keyword}] 第{page}页 - 没有更多数据")
                return

            self.logger.info(f"✓ [{city}][{keyword}] 第{page}页 - 获取到 {len(job_list)} 条职位")

            for job in job_list:
                item = {
                    'platform': '51job',
                    'job_title': job.get('jobName'),
                    'company_name': job.get('companyName'),
                    'salary': job.get('provideSalaryString'),
                    'city': city,
                    'experience': job.get('workYearString'),
                    'education': job.get('degreeString'),
                    'job_type': job.get('jobType'),
                    'company_size': job.get('companySizeString'),
                    'company_industry': job.get('companyIndustry'),
                    'welfare': job.get('jobWelfareCodeDataList', ''),
                    'keyword': keyword,
                }

                yield item

        except json.JSONDecodeError as e:
            self.logger.error(f"❌ [{city}][{keyword}] 第{page}页 - JSON解析失败: {e}")
            self.logger.debug(f"响应内容: {response.text[:500]}")
        except Exception as e:
            self.logger.error(f"❌ [{city}][{keyword}] 第{page}页 - 解析失败: {e}", exc_info=True)