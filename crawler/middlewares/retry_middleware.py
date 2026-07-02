# crawler/middlewares/retry_middleware.py
"""
智能重试中间件 - 针对反爬虫的特殊处理
"""
import time
import logging
from scrapy.downloadermiddlewares.retry import RetryMiddleware
from scrapy.utils.response import response_status_message

logger = logging.getLogger(__name__)


class SmartRetryMiddleware(RetryMiddleware):
    """智能重试中间件"""

    def __init__(self, settings):
        super().__init__(settings)
        self.backoff_base = 30  # 基础退避时间(秒)

    def process_response(self, request, response, spider):
        # 检测反爬虫响应
        if self._is_anti_spider_response(response):
            retry_times = request.meta.get('retry_times', 0) + 1

            # 计算退避时间
            backoff_time = self.backoff_base * (2 ** retry_times)

            logger.warning(
                f"检测到反爬虫 {response.url} "
                f"(第{retry_times}次重试), "
                f"等待{backoff_time}秒后重试..."
            )

            # 等待后重试
            time.sleep(backoff_time)

            return self._retry(request, f"反爬虫检测", spider) or response

        return super().process_response(request, response, spider)

    def _is_anti_spider_response(self, response):
        """检测是否是反爬虫响应"""
        # 检查状态码
        if response.status == 403:
            return True

        # 检查响应内容
        if response.status == 200:
            text = response.text.lower()
            anti_spider_keywords = [
                '访问行为异常',
                'ip地址存在异常',
                '安全验证',
                '访问过于频繁',
                '请稍后再试',
                'captcha',
                '验证码',
            ]
            return any(keyword in text for keyword in anti_spider_keywords)

        return False