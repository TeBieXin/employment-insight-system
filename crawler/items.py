# crawler/items.py
"""
Scrapy Item 定义 - 岗位数据结构
"""
import scrapy


class JobItem(scrapy.Item):
    """招聘岗位数据项"""

    # ---- 职位基本信息 ----
    job_title = scrapy.Field()       # 职位名称
    company_name = scrapy.Field()    # 公司名称
    company_type = scrapy.Field()    # 公司类型
    company_size = scrapy.Field()    # 公司规模
    industry = scrapy.Field()        # 所属行业

    # ---- 地理信息 ----
    city = scrapy.Field()            # 城市
    district = scrapy.Field()        # 区

    # ---- 薪资信息 ----
    salary_min = scrapy.Field()      # 最低月薪(元)
    salary_max = scrapy.Field()      # 最高月薪(元)
    salary_avg = scrapy.Field()      # 平均月薪(元)
    salary_text = scrapy.Field()     # 薪资原文
    salary_months = scrapy.Field()   # 年薪月数

    # ---- 要求 ----
    experience = scrapy.Field()      # 经验要求
    education = scrapy.Field()       # 学历要求
    job_type = scrapy.Field()        # 工作类型

    # ---- 详情 ----
    skills = scrapy.Field()          # 技能标签(list)
    description = scrapy.Field()     # 岗位描述
    welfare = scrapy.Field()         # 福利标签(list)

    # ---- 元数据 ----
    source = scrapy.Field()          # 来源平台
    source_url = scrapy.Field()      # 原始URL
    source_id = scrapy.Field()       # 平台唯一ID
    publish_time = scrapy.Field()    # 发布时间
    crawl_time = scrapy.Field()      # 爬取时间