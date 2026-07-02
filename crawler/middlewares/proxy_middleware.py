# crawler/middlewares/proxy_middleware.py
"""
代理 IP 中间件
支持从代理池获取代理、失败自动切换
"""
import requests
from scrapy.exceptions import NotConfigured


class ProxyMiddleware:
    """动态代理中间件"""

    def __init__(self, proxy_enabled, proxy_pool_url):
        self.proxy_enabled = proxy_enabled
        self.proxy_pool_url = proxy_pool_url

    @classmethod
    def from_crawler(cls, crawler):
        proxy_enabled = crawler.settings.getbool("PROXY_ENABLED", False)
        proxy_pool_url = crawler.settings.get("PROXY_POOL_URL", "")

        if not proxy_enabled:
            raise NotConfigured("代理未启用")

        return cls(proxy_enabled, proxy_pool_url)

    def _get_proxy(self):
        """从代理池获取代理"""
        try:
            resp = requests.get(self.proxy_pool_url, timeout=5)
            if resp.status_code == 200:
                proxy = resp.json().get("proxy") or resp.text.strip()
                return f"http://{proxy}"
        except Exception:
            pass
        return None

    def process_request(self, request, spider):
        if not self.proxy_enabled:
            return

        proxy = self._get_proxy()
        if proxy:
            request.meta["proxy"] = proxy
            spider.logger.debug(f"使用代理: {proxy}")

    def process_exception(self, request, exception, spider):
        """请求异常时切换代理"""
        if self.proxy_enabled:
            proxy = self._get_proxy()
            if proxy:
                request.meta["proxy"] = proxy
                spider.logger.warning(f"代理异常，切换至: {proxy}")
                return request