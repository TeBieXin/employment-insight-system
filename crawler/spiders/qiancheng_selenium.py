# crawler/spiders/qiancheng_selenium.py
"""
前程无忧 Selenium爬虫 - 完整版
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import random
import re
import hashlib
import scrapy
from scrapy import signals


class QianchengSeleniumSpider(scrapy.Spider):
    name = "qiancheng_selenium"

    custom_settings = {
        'DOWNLOAD_DELAY': 5,
        'CONCURRENT_REQUESTS': 1,
    }

    def __init__(self, keywords=None, cities=None, max_pages=None, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if isinstance(keywords, str):
            self.keywords = keywords.split(",")
        elif isinstance(keywords, list):
            self.keywords = keywords
        else:
            self.keywords = ["Python开发"]

        if isinstance(cities, str):
            self.cities = cities.split(",")
        elif isinstance(cities, list):
            self.cities = cities
        else:
            self.cities = ["北京"]

        # 接收 max_pages 参数
        self.max_pages = int(max_pages) if max_pages else 3
        self.driver = None

        self.logger.info(f"✓ 前程无忧(Selenium)爬虫初始化")
        self.logger.info(f"  关键词: {self.keywords}")
        self.logger.info(f"  城市: {self.cities}")
        self.logger.info(f"  最大页数: {self.max_pages}")

    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        spider = super().from_crawler(crawler, *args, **kwargs)
        crawler.signals.connect(spider.spider_opened, signal=signals.spider_opened)
        crawler.signals.connect(spider.spider_closed, signal=signals.spider_closed)
        return spider

    def spider_opened(self, spider):
        """初始化浏览器"""
        self.logger.info("🌐 初始化Chrome浏览器...")

        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument(
            'user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
            })
            self.logger.info("✓ Chrome浏览器初始化成功")
        except Exception as e:
            self.logger.error(f"❌ 浏览器初始化失败: {e}")
            raise

    def spider_closed(self, spider):
        """关闭浏览器"""
        if self.driver:
            self.driver.quit()
            self.logger.info("✓ Chrome浏览器已关闭")

    def start_requests(self):
        """使用Selenium爬取数据"""
        from settings import CITY_CODE_MAP

        for keyword in self.keywords:
            for city in self.cities:
                city_code = CITY_CODE_MAP.get("51job", {}).get(city)
                if not city_code:
                    self.logger.warning(f"未找到城市编码: {city}")
                    continue

                for page in range(1, self.max_pages + 1):
                    try:
                        self.logger.info(f"📤 [{city}][{keyword}] 第{page}页")

                        url = (
                            f"https://we.51job.com/pc/search?"
                            f"keyword={keyword}&searchType=2&jobArea={city_code}&pageNum={page}"
                        )

                        self.driver.get(url)
                        time.sleep(random.uniform(2, 3))

                        # 等待职位元素出现
                        try:
                            WebDriverWait(self.driver, 5).until(
                                EC.presence_of_element_located((By.CSS_SELECTOR, ".joblist-item"))
                            )
                        except:
                            self.logger.warning(f"⚠️  职位列表未加载")
                            continue

                        # 滚动页面
                        # for _ in range(3):
                        #     self.driver.execute_script("window.scrollBy(0, 500);")
                        #     time.sleep(0.2)

                        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

                        # 解析职位
                        job_elements = self.driver.find_elements(By.CSS_SELECTOR, ".joblist-item")
                        count = 0

                        for idx, job_elem in enumerate(job_elements, 1):
                            try:
                                full_text = job_elem.text
                                lines = [l.strip() for l in full_text.split('\n') if l.strip()]

                                if len(lines) < 3:
                                    continue

                                # 提取基本字段
                                job_title = lines[0] if lines else ''
                                salary_text = lines[1] if len(lines) > 1 else ''

                                company_name = ''
                                for line in lines:
                                    if '公司' in line or '有限' in line or '集团' in line:
                                        company_name = line
                                        break

                                # 🔥 提取职位链接和ID
                                job_url = url  # 默认使用搜索页URL
                                source_id = ''

                                try:
                                    # 尝试获取职位详情链接
                                    link_elem = job_elem.find_element(By.CSS_SELECTOR, ".jobname a, .job-title a, a")
                                    job_url = link_elem.get_attribute('href') or url

                                    # 从URL提取ID
                                    match = re.search(r'jobid[=:](\d+)', job_url)
                                    if not match:
                                        match = re.search(r'/job/(\d+)', job_url)
                                    if not match:
                                        match = re.search(r'(\d{6,})', job_url)

                                    if match:
                                        source_id = match.group(1)
                                    else:
                                        # ← 改进：使用职位名+公司名+城市+当前时间戳+索引
                                        unique_str = f"{job_title}_{company_name}_{city}_{salary_text}_{page}_{idx}"  # ← 添加更多字段
                                        source_id = hashlib.md5(unique_str.encode()).hexdigest()[:16]

                                except Exception as e:
                                    # ← 改进：确保每条都唯一
                                    unique_str = f"{job_title}_{company_name}_{city}_{salary_text}_{int(time.time())}_{idx}_{random.randint(1000, 9999)}"
                                    source_id = hashlib.md5(unique_str.encode()).hexdigest()[:16]

                                # 提取福利标签
                                welfare_keywords = ['五险一金', '年终奖', '补贴', '旅游', '体检',
                                                   '做五休二', '带薪年假', '周末双休', '弹性工作']
                                welfare_tags = [l for l in lines if any(w in l for w in welfare_keywords)]
                                welfare = ','.join(welfare_tags[:5]) if welfare_tags else ''

                                # 提取行业、规模、类型
                                company_industry = ''
                                company_size = ''
                                company_type = ''

                                for line in lines:
                                    if any(ind in line for ind in ['软件', '金融', '互联网', '投资',
                                                                   '证券', '电子商务', '服务', '工程',
                                                                   '制药', '生物', '网络', '通信',
                                                                   '半导体', '计算机']):
                                        if '公司' not in line:
                                            company_industry = line
                                    elif '人' in line and any(num in line for num in ['50', '100', '500',
                                                                                      '1000', '少于', '10000']):
                                        company_size = line
                                    elif line in ['民营', '国企', '合资', '外资', '上市公司',
                                                 '已上市', '事业单位']:
                                        company_type = line

                                # 构建 item
                                item = {
                                    'job_title': job_title,
                                    'company_name': company_name,
                                    'company_type': company_type,
                                    'company_size': company_size,
                                    'industry': company_industry,
                                    'city': city,
                                    'district': '',
                                    'salary_min': None,
                                    'salary_max': None,
                                    'salary_avg': None,
                                    'salary_text': salary_text,
                                    'salary_months': 12,
                                    'experience': '经验不限',
                                    'education': '学历不限',
                                    'job_type': '全职',
                                    'skills': '[]',
                                    'description': '',
                                    'welfare': welfare,
                                    'source': '51job',
                                    'source_url': job_url,
                                    'source_id': source_id,  # ← 现在有唯一值了
                                    'publish_time': None,
                                    'crawl_time': None,
                                }

                                if item['job_title'] and item['salary_text']:
                                    self.logger.debug(f"  提取: {job_title[:30]} (ID: {source_id[:8]}...)")
                                    yield item
                                    count += 1

                            except Exception as e:
                                self.logger.debug(f"解析单条失败: {e}")
                                continue

                        self.logger.info(f"✓ [{city}][{keyword}] 第{page}页 - 成功提取 {count} 条")
                        time.sleep(random.uniform(2, 3))

                    except Exception as e:
                        self.logger.error(f"❌ [{city}][{keyword}] 第{page}页失败: {e}")
                        continue

        # 结束信号
        yield scrapy.Request(
            url='https://www.51job.com/favicon.ico',
            callback=lambda x: None,
            dont_filter=True
        )