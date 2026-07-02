# crawler/pipelines/mysql_pipeline.py
"""
MySQL 存储管道
- 连接池管理
- 批量插入
- 去重检查
- 技能关联
"""
import json
import time
import hashlib
import pymysql
from dbutils.pooled_db import PooledDB
from scrapy.exceptions import DropItem


class MySQLPipeline:
    """MySQL 数据存储管道"""

    def __init__(self, mysql_config):
        self.mysql_config = mysql_config
        self.pool = None
        self.buffer = []
        self.buffer_size = 50  # 每50条批量写入

    @classmethod
    def from_crawler(cls, crawler):
        mysql_config = crawler.settings.get("MYSQL_CONFIG")
        return cls(mysql_config)

    def open_spider(self, spider):
        """爬虫启动时创建连接池"""
        self.pool = PooledDB(
            creator=pymysql,
            maxconnections=10,
            mincached=2,
            maxcached=5,
            blocking=True,
            **self.mysql_config,
        )
        spider.logger.info("MySQL 连接池已创建")

    def close_spider(self, spider):
        """爬虫关闭时刷新缓冲区并关闭连接池"""
        if self.buffer:
            self._flush(spider)
        if self.pool:
            self.pool.close()
        spider.logger.info(f"MySQL 管道已关闭")

    def process_item(self, item, spider):
        """处理每条数据"""
        # 🔥 如果 source_id 为空，生成一个唯一ID
        if not item.get('source_id'):
            item['source_id'] = self._generate_source_id(item)

        self.buffer.append(dict(item))
        if len(self.buffer) >= self.buffer_size:
            self._flush(spider)
        return item

    def _generate_source_id(self, item):
        """生成唯一的 source_id"""
        # 方案：使用职位名+公司名+城市的 MD5 hash
        unique_str = f"{item.get('job_title', '')}_{item.get('company_name', '')}_{item.get('city', '')}"
        return hashlib.md5(unique_str.encode('utf-8')).hexdigest()[:16]

    def _flush(self, spider):
        """批量写入数据库"""
        if not self.buffer:
            spider.logger.warning("⚠️  缓冲区为空，跳过写入")
            return

        spider.logger.info(f"🔵 开始批量写入 {len(self.buffer)} 条数据...")

        conn = self.pool.connection()
        cursor = conn.cursor()
        inserted = 0
        failed = 0
        duplicated = 0

        try:
            for idx, data in enumerate(self.buffer, 1):
                try:
                    # 🔥 完整版 SQL
                    sql = """
                    INSERT INTO job_data (
                        job_title, company_name, company_type, company_size,
                        industry, city, district,
                        salary_min, salary_max, salary_avg, salary_text, salary_months,
                        experience, education, job_type,
                        skills, description, welfare,
                        source, source_url, source_id,
                        publish_time, crawl_time
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, NOW()
                    )
                    """

                    cursor.execute(sql, (
                        data.get('job_title', '')[:200],
                        data.get('company_name', '')[:200],
                        data.get('company_type', '')[:50],
                        data.get('company_size', '')[:50],
                        data.get('industry', '')[:100],
                        data.get('city', '')[:50],
                        data.get('district', '')[:50],
                        data.get('salary_min'),
                        data.get('salary_max'),
                        data.get('salary_avg'),
                        data.get('salary_text', '')[:50],
                        data.get('salary_months', 12),
                        data.get('experience', '')[:50],
                        data.get('education', '')[:50],
                        data.get('job_type', '')[:30],
                        data.get('skills', '[]'),
                        data.get('description', ''),
                        data.get('welfare', ''),
                        data.get('source', '51job')[:30],
                        data.get('source_url', '')[:500],
                        data.get('source_id', '')[:100],
                        data.get('publish_time'),
                    ))

                    if cursor.rowcount > 0:
                        inserted += 1
                        # 处理技能关联
                        job_id = cursor.lastrowid
                        self._insert_skills(cursor, job_id, data.get("skills", "[]"))
                        spider.logger.debug(
                            f"  ✓ [{idx}] 成功: {data.get('job_title')} (ID: {data.get('source_id', '')[:8]}...)")

                except pymysql.IntegrityError as e:
                    duplicated += 1
                    spider.logger.debug(
                        f"  ⏭️  [{idx}] 重复跳过: {data.get('job_title')} (ID: {data.get('source_id', '')[:8]}...)")
                except Exception as e:
                    failed += 1
                    spider.logger.error(f"  ❌ [{idx}] 失败: {e}")
                    spider.logger.error(f"     职位: {data.get('job_title')}")
                    spider.logger.error(f"     公司: {data.get('company_name')}")
                    spider.logger.error(f"     ID: {data.get('source_id')}")

            conn.commit()
            spider.logger.info(
                f"✅ 批量写入完成: 成功 {inserted} | 重复 {duplicated} | 失败 {failed} | 总计 {len(self.buffer)}"
            )

        except Exception as e:
            conn.rollback()
            spider.logger.error(f"❌ 批量写入异常: {e}")
            import traceback
            spider.logger.error(traceback.format_exc())
        finally:
            cursor.close()
            conn.close()
            self.buffer.clear()

    def _insert_skills(self, cursor, job_id, skills_json):
        """插入技能关联"""
        try:
            skills = json.loads(skills_json) if isinstance(skills_json, str) else skills_json
            for skill_name in skills:
                if not skill_name or not skill_name.strip():
                    continue

                skill_name = skill_name.strip()[:50]  # 限制长度

                # 确保技能存在
                cursor.execute(
                    "INSERT IGNORE INTO skill_tag (skill_name) VALUES (%s)",
                    (skill_name,)
                )

                # 获取技能ID
                cursor.execute(
                    "SELECT id FROM skill_tag WHERE skill_name = %s",
                    (skill_name,)
                )
                row = cursor.fetchone()

                if row:
                    skill_id = row[0]
                    # 插入关联关系
                    cursor.execute(
                        "INSERT IGNORE INTO job_skill_rel (job_id, skill_id) VALUES (%s, %s)",
                        (job_id, skill_id)
                    )
                    # 更新技能计数
                    cursor.execute(
                        "UPDATE skill_tag SET job_count = job_count + 1 WHERE id = %s",
                        (skill_id,)
                    )
        except Exception as e:
            # 技能关联失败不影响主数据
            pass