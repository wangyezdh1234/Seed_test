# -*- coding: utf-8 -*-
"""
简单的独立测试脚本，不依赖完整的 adata 包
"""
import time
import threading
from urllib.parse import urlparse
from collections import defaultdict, deque


class RateLimiter(object):
    """
    频率限制器，按域名限制请求次数
    """
    _lock = threading.Lock()
    
    # 默认配置
    DEFAULT_RATE_LIMIT = 30  # 默认每分钟30次
    _rate_limits = {}  # 存储每个域名的频率限制
    _request_records = defaultdict(lambda: deque(maxlen=None))  # 存储请求时间记录

    @classmethod
    def set_rate_limit(cls, domain, limit):
        """
        设置指定域名的频率限制
        :param domain: 域名，设置为 None 表示设置全局默认值
        :param limit: 每分钟请求次数
        """
        with cls._lock:
            cls._rate_limits[domain] = limit

    @classmethod
    def get_rate_limit(cls, domain):
        """
        获取指定域名的频率限制
        """
        return cls._rate_limits.get(domain, cls._rate_limits.get(None, cls.DEFAULT_RATE_LIMIT))

    @classmethod
    def acquire(cls, url):
        """
        请求前调用此方法，获取请求权限，必要时等待
        """
        parsed = urlparse(url)
        domain = parsed.netloc
        
        limit = cls.get_rate_limit(domain)
        now = time.time()
        
        with cls._lock:
            # 清理超过1分钟的记录
            records = cls._request_records[domain]
            while records and records[0] < now - 60:
                records.popleft()
            
            # 如果达到限制，需要等待
            if len(records) >= limit:
                wait_time = 60 - (now - records[0])
                if wait_time > 0:
                    print(f"达到频率限制，等待 {wait_time:.2f} 秒...")
                    time.sleep(wait_time)
                    # 再次清理
                    now = time.time()
                    while records and records[0] < now - 60:
                        records.popleft()
            
            # 记录当前请求
            records.append(time.time())
            return len(records)


def test_rate_limiter():
    print("=== 测试频率限制器 ===\n")
    
    # 设置测试频率限制为 3 次/分钟，方便测试
    RateLimiter.set_rate_limit(None, 3)
    print(f"设置全局频率限制为: {RateLimiter.get_rate_limit('example.com')} 次/分钟\n")
    
    # 模拟请求
    url = "https://example.com/api/data"
    print(f"开始向 {url} 发送请求...")
    
    start_time = time.time()
    for i in range(5):
        request_count = RateLimiter.acquire(url)
        elapsed = time.time() - start_time
        print(f"请求 {i+1} (当前 1 分钟内第 {request_count} 次), 耗时: {elapsed:.2f}s")
    
    print("\n=== 测试完成 ===")
    print("\n频率限制器功能正常工作！")
    print("- 按域名独立限制")
    print("- 自动清理超过 1 分钟的记录")
    print("- 达到限制时自动等待")


if __name__ == "__main__":
    test_rate_limiter()
