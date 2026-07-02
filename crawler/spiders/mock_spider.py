# crawler/spiders/mock_spider.py
"""
模拟数据生成爬虫
生成符合真实分布的测试数据，用于前期开发和演示
"""
import random
import json
from datetime import datetime, timedelta
import scrapy
from items import JobItem


class MockSpider(scrapy.Spider):
    name = "mock"

    def __init__(self, count=5000, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.count = int(count)

    # ==================== 数据池 ====================
    CITIES_WEIGHT = {
        "北京": 20, "上海": 18, "深圳": 16, "广州": 14, "杭州": 12,
        "成都": 10, "武汉": 8, "南京": 8, "西安": 6, "长沙": 6,
        "重庆": 5, "苏州": 5, "天津": 4, "郑州": 4, "青岛": 3,
    }

    DISTRICTS = {
        "北京": ["海淀区", "朝阳区", "西城区", "东城区", "丰台区", "大兴区", "昌平区"],
        "上海": ["浦东新区", "徐汇区", "黄浦区", "静安区", "长宁区", "杨浦区", "虹口区"],
        "深圳": ["南山区", "福田区", "宝安区", "龙岗区", "龙华区", "罗湖区"],
        "广州": ["天河区", "海珠区", "越秀区", "白云区", "番禺区", "黄埔区"],
        "杭州": ["西湖区", "余杭区", "滨江区", "拱墅区", "萧山区", "上城区"],
    }

    JOB_TEMPLATES = {
        "Java开发工程师": {
            "salary_range": (10, 35), "skills": ["Java", "SpringBoot", "MySQL", "Redis", "MyBatis", "微服务", "Spring Cloud", "Linux", "Git"],
            "education": ["本科", "硕士"], "industry": ["互联网", "软件服务", "金融科技"],
        },
        "Python开发工程师": {
            "salary_range": (10, 30), "skills": ["Python", "Django", "Flask", "FastAPI", "MySQL", "Redis", "Docker", "Linux"],
            "education": ["本科", "硕士"], "industry": ["互联网", "人工智能", "数据服务"],
        },
        "前端开发工程师": {
            "salary_range": (8, 30), "skills": ["JavaScript", "TypeScript", "Vue", "React", "HTML5", "CSS3", "Webpack", "Node.js", "Git"],
            "education": ["大专", "本科"], "industry": ["互联网", "电子商务", "软件服务"],
        },
        "数据分析师": {
            "salary_range": (8, 25), "skills": ["Python", "SQL", "Excel", "数据分析", "数据可视化", "统计学", "Tableau", "SPSS"],
            "education": ["本科", "硕士"], "industry": ["互联网", "金融", "咨询"],
        },
        "算法工程师": {
            "salary_range": (20, 60), "skills": ["Python", "机器学习", "深度学习", "PyTorch", "TensorFlow", "NLP", "计算机视觉", "算法"],
            "education": ["硕士", "博士"], "industry": ["人工智能", "互联网", "自动驾驶"],
        },
        "产品经理": {
            "salary_range": (10, 35), "skills": ["产品设计", "需求分析", "项目管理", "数据分析", "Axure", "用户研究"],
            "education": ["本科", "硕士"], "industry": ["互联网", "电子商务", "移动互联网"],
        },
        "测试工程师": {
            "salary_range": (7, 22), "skills": ["测试用例", "自动化测试", "Selenium", "Python", "性能测试", "Jmeter", "Linux"],
            "education": ["大专", "本科"], "industry": ["互联网", "软件服务", "通信"],
        },
        "运维工程师": {
            "salary_range": (8, 25), "skills": ["Linux", "Docker", "Kubernetes", "Shell", "Nginx", "监控", "CI/CD", "Python"],
            "education": ["大专", "本科"], "industry": ["互联网", "云计算", "IT服务"],
        },
        "大数据开发工程师": {
            "salary_range": (15, 40), "skills": ["Java", "Spark", "Hadoop", "Flink", "Kafka", "Hive", "SQL", "Python", "数据仓库"],
            "education": ["本科", "硕士"], "industry": ["互联网", "大数据", "金融科技"],
        },
        "Go开发工程师": {
            "salary_range": (15, 40), "skills": ["Go", "Golang", "MySQL", "Redis", "Docker", "Kubernetes", "微服务", "gRPC", "Linux"],
            "education": ["本科", "硕士"], "industry": ["互联网", "云计算", "区块链"],
        },
        "Android开发工程师": {
            "salary_range": (10, 30), "skills": ["Java", "Kotlin", "Android", "Flutter", "移动开发", "Git"],
            "education": ["本科"], "industry": ["互联网", "移动互联网", "电子商务"],
        },
        "UI设计师": {
            "salary_range": (6, 20), "skills": ["Figma", "Sketch", "Photoshop", "Illustrator", "UI设计", "交互设计"],
            "education": ["大专", "本科"], "industry": ["互联网", "广告", "设计"],
        },
        "网络安全工程师": {
            "salary_range": (12, 35), "skills": ["网络安全", "渗透测试", "漏洞分析", "Linux", "Python", "安全审计"],
            "education": ["本科", "硕士"], "industry": ["网络安全", "互联网", "金融"],
        },
        "DevOps工程师": {
            "salary_range": (15, 40), "skills": ["Docker", "Kubernetes", "Jenkins", "CI/CD", "Linux", "Python", "Terraform", "AWS"],
            "education": ["本科", "硕士"], "industry": ["互联网", "云计算", "IT服务"],
        },
        "架构师": {
            "salary_range": (30, 70), "skills": ["Java", "微服务", "分布式", "高并发", "架构设计", "Spring Cloud", "Kubernetes", "中间件"],
            "education": ["本科", "硕士"], "industry": ["互联网", "金融科技", "软件服务"],
        },
    }

    COMPANY_NAMES = [
        "字节跳动", "阿里巴巴", "腾讯", "美团", "京东", "百度", "网易", "华为",
        "小米", "滴滴", "快手", "拼多多", "蚂蚁集团", "哔哩哔哩", "携程",
        "新浪微博", "知乎", "搜狐", "360", "猎豹移动",
        "用友网络", "金蝶软件", "浪潮信息", "中软国际", "东软集团",
        "科大讯飞", "商汤科技", "旷视科技", "依图科技", "云从科技",
        "深信服", "奇安信", "启明星辰", "绿盟科技",
        "数字未来科技", "云端智联", "智慧星辰", "创新互动", "极光数据",
        "飞鸟科技", "蓝海数据", "晨曦软件", "天宇信息", "远景智能",
    ]

    COMPANY_TYPES = ["民营", "国企", "外企", "合资", "上市公司", "创业公司"]
    COMPANY_SIZES = ["少于50人", "50-150人", "150-500人", "500-2000人", "2000-5000人", "5000-10000人", "10000人以上"]
    EXPERIENCES = ["应届生", "1-3年", "3-5年", "5-10年", "10年以上", "经验不限"]
    SOURCES = ["boss", "zhilian", "51job"]

    WELFARE_POOL = [
        "五险一金", "带薪年假", "年终奖", "股票期权", "免费三餐",
        "弹性工作", "定期体检", "节日福利", "团建活动", "加班补贴",
        "交通补贴", "住房补贴", "通讯补贴", "培训机会", "晋升空间",
    ]

    def start_requests(self):
        # Scrapy 要求必须 yield Request, 这里用占位请求
        yield scrapy.Request(
            url="data:,",  # 空请求
            callback=self.generate_data,
            dont_filter=True,
        )

    def generate_data(self, response):
        """生成模拟数据"""
        self.logger.info(f"开始生成 {self.count} 条模拟数据...")

        cities = list(self.CITIES_WEIGHT.keys())
        weights = list(self.CITIES_WEIGHT.values())
        job_types = list(self.JOB_TEMPLATES.keys())

        for i in range(self.count):
            # 加权随机选择城市
            city = random.choices(cities, weights=weights, k=1)[0]
            # 随机职位类型
            job_type = random.choice(job_types)
            template = self.JOB_TEMPLATES[job_type]

            # 薪资（正态分布）
            s_min, s_max = template["salary_range"]
            base = random.gauss((s_min + s_max) / 2, (s_max - s_min) / 4)
            base = max(s_min, min(s_max, base))
            salary_min = int(base * 0.85) * 1000
            salary_max = int(base * 1.15) * 1000

            # 城市薪资系数
            city_factor = {
                "北京": 1.15, "上海": 1.12, "深圳": 1.10, "广州": 1.0,
                "杭州": 1.08, "成都": 0.85, "武汉": 0.83, "南京": 0.95,
            }.get(city, 0.85)
            salary_min = int(salary_min * city_factor)
            salary_max = int(salary_max * city_factor)

            # 随机技能子集
            all_skills = template["skills"]
            num_skills = random.randint(3, min(7, len(all_skills)))
            skills = random.sample(all_skills, num_skills)

            # 随机公司
            company = random.choice(self.COMPANY_NAMES)
            # 随机月数
            months = random.choice([12, 13, 14, 15, 16])

            # 发布时间（最近90天）
            days_ago = random.randint(0, 90)
            pub_date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")

            item = JobItem()
            item["job_title"] = job_type
            item["company_name"] = company
            item["company_type"] = random.choice(self.COMPANY_TYPES)
            item["company_size"] = random.choice(self.COMPANY_SIZES)
            item["industry"] = random.choice(template["industry"])
            item["city"] = city
            item["district"] = random.choice(self.DISTRICTS.get(city, [""]))
            item["salary_min"] = salary_min
            item["salary_max"] = salary_max
            item["salary_avg"] = (salary_min + salary_max) // 2
            item["salary_text"] = f"{salary_min // 1000}-{salary_max // 1000}K·{months}薪"
            item["salary_months"] = months
            item["experience"] = random.choice(self.EXPERIENCES)
            item["education"] = random.choice(template["education"])
            item["job_type"] = "全职"
            item["skills"] = skills
            item["description"] = self._gen_description(job_type, skills, template)
            item["welfare"] = random.sample(self.WELFARE_POOL, random.randint(3, 8))
            item["source"] = random.choice(self.SOURCES)
            item["source_id"] = f"mock_{i}_{random.randint(10000, 99999)}"
            item["source_url"] = f"https://mock.example.com/job/{item['source_id']}"
            item["publish_time"] = pub_date
            item["crawl_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            yield item

        self.logger.info(f"模拟数据生成完成: {self.count} 条")

    def _gen_description(self, title, skills, template):
        """生成模拟职位描述"""
        skill_str = "、".join(skills)
        industry = random.choice(template["industry"])
        return (
            f"【岗位职责】\n"
            f"1. 负责{industry}领域{title}相关工作，参与核心系统的设计与开发；\n"
            f"2. 熟练使用 {skill_str} 等技术栈，编写高质量代码；\n"
            f"3. 参与技术方案设计、代码评审，持续优化系统性能；\n"
            f"4. 与产品、测试团队紧密协作，确保项目按时交付；\n"
            f"5. 关注业界技术动态，推动团队技术升级。\n\n"
            f"【任职要求】\n"
            f"1. 计算机相关专业，{random.choice(template['education'])}及以上学历；\n"
            f"2. 精通 {skills[0]}，熟悉 {', '.join(skills[1:3])} 等相关技术；\n"
            f"3. 具备良好的编码习惯和团队协作能力；\n"
            f"4. 有{industry}行业经验者优先。"
        )