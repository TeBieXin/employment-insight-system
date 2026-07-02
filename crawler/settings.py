# crawler/settings.py
"""
Scrapy 爬虫全局配置
"""

BOT_NAME = "employment_crawler"
SPIDER_MODULES = ["spiders"]
NEWSPIDER_MODULE = "spiders"

# ===================== 基本配置 =====================
ROBOTSTXT_OBEY = False
CONCURRENT_REQUESTS = 1  # 降低并发
DOWNLOAD_DELAY = 15  # 增加延迟到15秒
RANDOMIZE_DOWNLOAD_DELAY = True
CONCURRENT_REQUESTS_PER_DOMAIN = 1  # 每个域名只允许1个并发
CONCURRENT_REQUESTS_PER_IP = 1  # 每个IP只允许1个并发
COOKIES_ENABLED = True
TELNETCONSOLE_ENABLED = False

# ===================== 自动限速(重要!) =====================
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 10  # 初始延迟
AUTOTHROTTLE_MAX_DELAY = 60  # 最大延迟
AUTOTHROTTLE_TARGET_CONCURRENCY = 0.5  # 目标并发数
AUTOTHROTTLE_DEBUG = True  # 显示限速信息

# ===================== 超时配置 =====================
DOWNLOAD_TIMEOUT = 30
DOWNLOAD_MAXSIZE = 0
DOWNLOAD_WARNSIZE = 0

# ===================== 请求头 =====================
DEFAULT_REQUEST_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
}

# ===================== 中间件 =====================
DOWNLOADER_MIDDLEWARES = {
    "scrapy.downloadermiddlewares.useragent.UserAgentMiddleware": None,
    "middlewares.ua_middleware.RandomUserAgentMiddleware": 400,
    "middlewares.proxy_middleware.ProxyMiddleware": 410,
    "middlewares.retry_middleware.SmartRetryMiddleware": 550,
    "scrapy.downloadermiddlewares.retry.RetryMiddleware": None,
}

# ===================== 管道 =====================
ITEM_PIPELINES = {
    "pipelines.clean_pipeline.DataCleanPipeline": 200,
    "pipelines.mysql_pipeline.MySQLPipeline": 300,
}

# ===================== 重试配置 =====================
RETRY_ENABLED = True
RETRY_TIMES = 5  # 增加重试次数
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429, 403]  # 添加403
RETRY_PRIORITY_ADJUST = -1

# ===================== 日志 =====================
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s [%(name)s] %(levelname)s: %(message)s"

# ===================== 数据库配置 =====================
MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "mysql",
    "database": "employment_insight",
    "charset": "utf8mb4",
}

# ===================== 代理配置 =====================
PROXY_ENABLED = False  # 如果有代理池,建议开启
PROXY_POOL_URL = "http://127.0.0.1:5010/get/"

# ===================== 爬虫参数 =====================
MAX_PAGES = 5  # 减少到5页,避免触发反爬

# 减少关键词数量,分批爬取
DEFAULT_KEYWORDS = [
    "Java开发",
    "Python开发",
    "前端开发",
]

DEFAULT_CITIES = [
    "北京",
    "上海",
    "深圳",
]

# 城市编码映射
CITY_CODE_MAP = {
    "boss": {
        "北京": "101010100", "上海": "101020100", "广州": "101280100",
        "深圳": "101280600", "杭州": "101210100", "成都": "101270100",
        "武汉": "101200100", "南京": "101190100", "西安": "101110100",
        "长沙": "101250100", "重庆": "101040100", "苏州": "101190400",
        "天津": "101030100", "郑州": "101180100", "青岛": "101120200",
    },
    "zhilian": {
        "北京": "530", "上海": "538", "广州": "763",
        "深圳": "765", "杭州": "653", "成都": "801",
        "武汉": "736", "南京": "635", "西安": "854",
        "长沙": "749", "重庆": "551", "苏州": "639",
        "天津": "531", "郑州": "719", "青岛": "570",
    },
    "51job": {
        "北京": "010000", "上海": "020000", "广州": "030200",
        "深圳": "040000", "杭州": "080200", "成都": "090200",
        "武汉": "180200", "南京": "070200", "西安": "200200",
        "长沙": "190200", "重庆": "060000", "苏州": "070300",
        "天津": "050000", "郑州": "170200", "青岛": "120300",
    },
}

# ===================== 针对不同网站的配置 =====================
SPIDER_CUSTOM_SETTINGS = {
    "boss": {
        "DOWNLOAD_DELAY": 20,  # BOSS最严格
        "CONCURRENT_REQUESTS": 1,
    },
    "qiancheng": {
        "DOWNLOAD_DELAY": 10,
        "CONCURRENT_REQUESTS": 1,
    },
    "zhilian": {
        "DOWNLOAD_DELAY": 15,
        "CONCURRENT_REQUESTS": 1,
    },
}

# ===================== 全国城市列表 =====================
ALL_CITIES = [
    # 一线
    "北京", "上海", "广州", "深圳",
    # 新一线
    "成都", "杭州", "重庆", "武汉", "西安", "苏州", "南京", "天津",
    "郑州", "长沙", "东莞", "佛山", "宁波", "合肥", "青岛",
    # 二线
    "昆明", "沈阳", "济南", "无锡", "厦门", "福州", "温州", "哈尔滨",
    "大连", "贵阳", "南宁", "泉州", "石家庄", "长春", "南昌", "惠州",
    "常州", "嘉兴", "徐州", "南通", "太原", "珠海", "中山", "兰州",
    "烟台", "潍坊", "保定",
]

# ===================== 技术岗位关键词 =====================
TECH_KEYWORDS = [
    "Java开发", "Python开发", "前端开发", "后端开发", "全栈开发",
    "Android开发", "iOS开发", "C++开发", "Go开发", "PHP开发",
    "算法工程师", "机器学习", "数据分析", "大数据开发", "测试工程师",
    "运维工程师", "产品经理", "UI设计师",
]

# 完善51job城市编码
CITY_CODE_MAP["51job"].update({
    # 新一线
    "东莞": "030800", "佛山": "030600", "宁波": "080300", "合肥": "150200",
    # 二线
    "昆明": "250200", "沈阳": "230200", "济南": "120200", "无锡": "070400",
    "厦门": "110300", "福州": "110200", "温州": "080500", "哈尔滨": "220200",
    "大连": "230300", "贵阳": "240200", "南宁": "260200", "泉州": "110500",
    "石家庄": "130200", "长春": "220300", "南昌": "160200", "惠州": "031300",
    "常州": "070500", "嘉兴": "080400", "徐州": "071000", "南通": "070600",
    "太原": "140200", "珠海": "030400", "中山": "030500", "兰州": "210200",
    "烟台": "120400", "潍坊": "120700", "保定": "130600",
})