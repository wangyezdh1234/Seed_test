# -*- coding: utf-8 -*-
"""
代理:https://jahttp.zhimaruanjian.com/getapi/

@desc: adata 请求工具类
@author: 1nchaos
@time:2023/3/30
@log: 封装请求次数
"""

import threading
import time
from urllib.parse import urlparse
from collections import defaultdict, deque

import requests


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
                    time.sleep(wait_time)
                    # 再次清理
                    now = time.time()
                    while records and records[0] < now - 60:
                        records.popleft()
            
            # 记录当前请求
            records.append(time.time())


class SunProxy(object):
    _data = {}
    _instance_lock = threading.Lock()

    def __init__(self):
        pass

    def __new__(cls, *args, **kwargs):
        if not hasattr(SunProxy, "_instance"):
            with SunProxy._instance_lock:
                if not hasattr(SunProxy, "_instance"):
                    SunProxy._instance = object.__new__(cls)

    @classmethod
    def set(cls, key, value):
        cls._data[key] = value

    @classmethod
    def get(cls, key):
        return cls._data.get(key)

    @classmethod
    def delete(cls, key):
        if key in cls._data:
            del cls._data[key]


class SunRequests(object):
    def __init__(self, sun_proxy: SunProxy = None) -> None:
        super().__init__()
        self.sun_proxy = sun_proxy

    def set_rate_limit(self, domain=None, limit=30):
        """
        设置频率限制
        :param domain: 域名，设置为 None 表示设置全局默认值
        :param limit: 每分钟请求次数
        """
        RateLimiter.set_rate_limit(domain, limit)

    def request(self, method='get', url=None, times=3, retry_wait_time=1588, proxies=None, wait_time=None, rate_limit=True, **kwargs):
        """
        简单封装的请求，参考requests，增加循环次数和次数之间的等待时间
        :param proxies: 代理配置
        :param method: 请求方法： get；post
        :param url: url
        :param times: 次数，int
        :param retry_wait_time: 重试等待时间，毫秒
        :param wait_time: 等待时间：毫秒；表示每个请求的间隔时间，在请求之前等待sleep，主要用于防止请求太频繁的限制。
        :param rate_limit: 是否启用频率限制，默认True
        :param kwargs: 其它 requests 参数，用法相同
        :return: res
        """
        # 0. 频率限制
        if rate_limit and url:
            RateLimiter.acquire(url)
        # 1. 获取设置代理
        proxies = self.__get_proxies(proxies)
        # 2. 请求数据结果
        res = None
        for i in range(times):
            if wait_time:
                time.sleep(wait_time / 1000)
            res = requests.request(method=method, url=url, proxies=proxies, **kwargs)
            if res.status_code in (200, 404):
                return res
            time.sleep(retry_wait_time / 1000)
            if i == times - 1:
                return res
        return res

    def __get_proxies(self, proxies):
        """
        获取代理配置
        """
        if proxies is None:
            proxies = {}
        is_proxy = SunProxy.get('is_proxy')
        ip = SunProxy.get('ip')
        proxy_url = SunProxy.get('proxy_url')
        if not ip and is_proxy and proxy_url:
            ip = requests.get(url=proxy_url).text.replace('\r\n', '') \
                .replace('\r', '').replace('\n', '').replace('\t', '')
        if is_proxy and ip:
            proxies = {'https': f"http://{ip}", 'http': f"http://{ip}"}
        return proxies


sun_requests = SunRequests()
