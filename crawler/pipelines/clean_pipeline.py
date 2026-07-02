# crawler/pipelines/clean_pipeline.py
"""
数据清洗管道
- 薪资解析标准化
- 文本清洗
- 技能提取
- 字段校验
"""
import re
import json
from datetime import datetime


class DataCleanPipeline:
    """数据清洗与标准化"""

    # 已知技能关键词（用于从描述中提取技能）
    SKILL_KEYWORDS = [
        # 编程语言
        "Java", "Python", "JavaScript", "TypeScript", "Go", "Golang",
        "C\\+\\+", "C#", "PHP", "Rust", "Kotlin", "Swift", "Scala",
        "Ruby", "Perl", "Lua", "R语言", "MATLAB", "Shell", "SQL",
        # 前端
        "Vue", "React", "Angular", "Node\\.js", "jQuery", "Webpack",
        "Vite", "Next\\.js", "Nuxt", "HTML5", "CSS3", "SASS", "LESS",
        "Element", "Ant Design", "ECharts", "Three\\.js", "小程序",
        "uni-app", "Flutter", "React Native", "Electron",
        # 后端
        "Spring", "SpringBoot", "Spring Boot", "SpringCloud", "Spring Cloud",
        "MyBatis", "Hibernate", "Django", "Flask", "FastAPI",
        "Express", "Gin", "Beego", "Netty", "Dubbo", "gRPC",
        # 数据库
        "MySQL", "PostgreSQL", "Oracle", "SQL Server", "MongoDB",
        "Redis", "Elasticsearch", "Memcached", "ClickHouse",
        "Neo4j", "InfluxDB", "TiDB", "OceanBase", "HBase",
        # 中间件
        "Kafka", "RabbitMQ", "RocketMQ", "ZooKeeper", "Nacos",
        "Nginx", "Tomcat", "Apollo",
        # 大数据
        "Hadoop", "Spark", "Flink", "Hive", "Presto", "Doris",
        "数据仓库", "ETL", "OLAP", "数据湖",
        # AI
        "TensorFlow", "PyTorch", "Keras", "Scikit-learn",
        "NLP", "机器学习", "深度学习", "计算机视觉", "推荐系统",
        "大模型", "LLM", "AIGC", "ChatGPT", "RAG", "Transformer",
        "BERT", "GPT", "LangChain",
        # DevOps
        "Docker", "Kubernetes", "K8s", "Jenkins", "GitLab",
        "CI/CD", "Ansible", "Terraform", "Prometheus", "Grafana",
        # 云
        "AWS", "阿里云", "腾讯云", "华为云", "Azure",
        # 其他
        "Linux", "Git", "RESTful", "GraphQL", "WebSocket",
        "微服务", "分布式", "高并发", "多线程",
        "数据结构", "算法", "设计模式", "敏捷开发", "Scrum",
    ]

    # 预编译技能正则
    SKILL_PATTERNS = [
        (re.compile(rf"\b{kw}\b" if not any(c in kw for c in "\\+.") else kw, re.IGNORECASE), kw.replace("\\", ""))
        for kw in SKILL_KEYWORDS
    ]

    def process_item(self, item, spider):
        """处理每条数据"""
        # 1. 清洗文本字段
        item = self._clean_text_fields(item)

        # 2. 解析薪资
        item = self._parse_salary(item)

        # 3. 标准化学历
        item = self._normalize_education(item)

        # 4. 标准化经验
        item = self._normalize_experience(item)

        # 5. 提取技能（如果没有技能标签则从描述中提取）
        item = self._extract_skills(item)

        # 6. 设置爬取时间
        if not item.get("crawl_time"):
            item["crawl_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 7. 字段校验
        item = self._validate(item)

        return item

    def _clean_text_fields(self, item):
        """清洗文本：去除多余空白、HTML标签"""
        text_fields = ["job_title", "company_name", "description",
                       "industry", "city", "district"]
        for field in text_fields:
            val = item.get(field, "")
            if val:
                # 去HTML标签
                val = re.sub(r"<[^>]+>", "", str(val))
                # 合并空白
                val = re.sub(r"\s+", " ", val).strip()
                item[field] = val
        return item

    def _parse_salary(self, item):
        """
        解析薪资文本，统一转为月薪（元）
        支持格式:
          - "15-25K"           → 15000~25000
          - "15-25K·14薪"      → 15000~25000, months=14
          - "15k-25k"          → 15000~25000
          - "10-20万/年"       → 8333~16667
          - "1-2万"            → 10000~20000
          - "8千-1.2万"        → 8000~12000
          - "面议" / "薪资面议" → None
        """
        salary_text = item.get("salary_text", "") or ""
        item.setdefault("salary_min", None)
        item.setdefault("salary_max", None)
        item.setdefault("salary_avg", None)
        item.setdefault("salary_months", 12)

        if not salary_text or "面议" in salary_text:
            return item

        text = salary_text.strip().upper()

        # 提取薪资月数 (如 "·14薪", "·15薪")
        months_match = re.search(r"[·•×X](\d+)薪", text)
        if months_match:
            item["salary_months"] = int(months_match.group(1))

        salary_min = None
        salary_max = None

        # 格式: "15-25K" 或 "15K-25K"
        m = re.match(r"([\d.]+)\s*[K千]?\s*[-~至]\s*([\d.]+)\s*[K千]", text)
        if m:
            salary_min = int(float(m.group(1)) * 1000)
            salary_max = int(float(m.group(2)) * 1000)

        # 格式: "10-20万/年"
        if salary_min is None:
            m = re.match(r"([\d.]+)\s*[-~至]\s*([\d.]+)\s*万\s*/?\s*年", text)
            if m:
                salary_min = int(float(m.group(1)) * 10000 / 12)
                salary_max = int(float(m.group(2)) * 10000 / 12)

        # 格式: "1-2万" (月薪)
        if salary_min is None:
            m = re.match(r"([\d.]+)\s*[-~至]\s*([\d.]+)\s*万", text)
            if m:
                salary_min = int(float(m.group(1)) * 10000)
                salary_max = int(float(m.group(2)) * 10000)

        # 格式: "8千-1.2万"
        if salary_min is None:
            m = re.match(r"([\d.]+)\s*千\s*[-~至]\s*([\d.]+)\s*万", text)
            if m:
                salary_min = int(float(m.group(1)) * 1000)
                salary_max = int(float(m.group(2)) * 10000)

        # 格式: 纯数字 "15000-25000"
        if salary_min is None:
            m = re.match(r"(\d{4,})\s*[-~至]\s*(\d{4,})", text)
            if m:
                salary_min = int(m.group(1))
                salary_max = int(m.group(2))

        if salary_min and salary_max:
            item["salary_min"] = salary_min
            item["salary_max"] = salary_max
            item["salary_avg"] = (salary_min + salary_max) // 2

        return item

    def _normalize_education(self, item):
        """标准化学历要求"""
        edu = item.get("education", "") or ""
        edu_map = {
            "博士": "博士", "硕士": "硕士", "研究生": "硕士",
            "本科": "本科", "大专": "大专", "专科": "大专",
            "中专": "中专/中技", "中技": "中专/中技",
            "高中": "高中", "不限": "学历不限", "无要求": "学历不限",
        }
        for key, val in edu_map.items():
            if key in edu:
                item["education"] = val
                return item
        if not edu:
            item["education"] = "学历不限"
        return item

    def _normalize_experience(self, item):
        """标准化经验要求"""
        exp = item.get("experience", "") or ""
        if "不限" in exp or "无" in exp or not exp:
            item["experience"] = "经验不限"
        elif "应届" in exp or "在校" in exp:
            item["experience"] = "应届生"
        else:
            # 提取年限 "3-5年" → "3-5年"
            m = re.search(r"(\d+)[-~]?(\d+)?\s*年", exp)
            if m:
                if m.group(2):
                    item["experience"] = f"{m.group(1)}-{m.group(2)}年"
                else:
                    item["experience"] = f"{m.group(1)}年以上"
        return item

    def _extract_skills(self, item):
        """从技能标签和职位描述中提取技能"""
        existing_skills = item.get("skills") or []
        if isinstance(existing_skills, str):
            try:
                existing_skills = json.loads(existing_skills)
            except json.JSONDecodeError:
                existing_skills = [s.strip() for s in existing_skills.split(",") if s.strip()]

        # 从描述中补充提取
        desc = item.get("description", "") or ""
        title = item.get("job_title", "") or ""
        full_text = f"{title} {desc}"

        extracted = set(existing_skills)
        for pattern, skill_name in self.SKILL_PATTERNS:
            if pattern.search(full_text):
                extracted.add(skill_name)

        item["skills"] = list(extracted)
        return item

    def _validate(self, item):
        """基本字段校验"""
        # 必须有职位名
        if not item.get("job_title"):
            raise ValueError("职位名称为空，丢弃")

        # 确保 list 字段序列化
        for field in ["skills", "welfare"]:
            val = item.get(field)
            if isinstance(val, list):
                item[field] = json.dumps(val, ensure_ascii=False)
            elif val is None:
                item[field] = "[]"

        # 设置默认值
        item.setdefault("job_type", "全职")
        item.setdefault("status", 1)

        return item