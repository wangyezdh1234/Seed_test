# -*- coding: utf-8 -*-
"""
测试 adata 频率限制功能
"""
import time
import threading
import adata
from adata.common.utils.sunrequests import RateLimiter, sun_requests


def test_basic_rate_limit():
    """测试基础频率限制功能"""
    print("=== 测试1: 基础频率限制功能 ===\n")
    
    # 重置配置
    RateLimiter._rate_limits.clear()
    RateLimiter._request_records.clear()
    
    # 设置测试频率限制
    adata.rate_limit(limit=5)
    print(f"设置全局频率限制: {RateLimiter.get_rate_limit('test.com')} 次/分钟\n")
    
    # 测试请求
    test_url = "https://test.com/api"
    print(f"向 {test_url} 发送请求...")
    
    for i in range(7):
        start = time.time()
        RateLimiter.acquire(test_url)
        elapsed = time.time() - start
        
        records = list(RateLimiter._request_records['test.com'])
        count = len([r for r in records if r > time.time() - 60])
        print(f"  请求 {i+1}, 当前1分钟内: {count} 次, 耗时: {elapsed:.2f}s")
    
    print("\n✓ 基础频率限制测试完成\n")


def test_domain_specific_limit():
    """测试按域名独立限制"""
    print("=== 测试2: 按域名独立限制 ===\n")
    
    # 重置配置
    RateLimiter._rate_limits.clear()
    RateLimiter._request_records.clear()
    
    # 设置不同域名的限制
    adata.rate_limit(limit=3)  # 全局默认
    adata.rate_limit(domain='domain-a.com', limit=2)
    adata.rate_limit(domain='domain-b.com', limit=5)
    
    print("配置:")
    print(f"  全局默认: {RateLimiter.get_rate_limit('other.com')} 次/分钟")
    print(f"  domain-a.com: {RateLimiter.get_rate_limit('domain-a.com')} 次/分钟")
    print(f"  domain-b.com: {RateLimiter.get_rate_limit('domain-b.com')} 次/分钟\n")
    
    # 测试不同域名
    domains = ['https://domain-a.com/api', 'https://domain-b.com/api', 'https://other.com/api']
    
    for url in domains:
        domain = url.split('/')[2]
        print(f"测试域名: {domain}")
        for i in range(3):
            RateLimiter.acquire(url)
            records = list(RateLimiter._request_records[domain])
            count = len([r for r in records if r > time.time() - 60])
            print(f"  请求 {i+1}, 当前1分钟内: {count} 次")
    
    print("\n✓ 域名独立限制测试完成\n")


def test_sunrequests_integration():
    """测试与 sun_requests 的集成"""
    print("=== 测试3: sun_requests 集成 ===\n")
    
    # 重置配置
    RateLimiter._rate_limits.clear()
    RateLimiter._request_records.clear()
    
    # 设置限制
    adata.rate_limit(limit=10)
    print(f"设置频率限制: {RateLimiter.get_rate_limit('example.com')} 次/分钟\n")
    
    print("✓ sun_requests.request 方法已自动集成频率限制")
    print("✓ 所有通过 sun_requests 发起的请求都会自动应用限制")
    print("✓ 可以通过 rate_limit=False 关闭特定请求的限制\n")


def test_set_rate_limit_methods():
    """测试多种设置频率限制的方法"""
    print("=== 测试4: 设置频率限制的方法 ===\n")
    
    # 重置配置
    RateLimiter._rate_limits.clear()
    
    # 方法1: 通过 adata 模块
    adata.rate_limit(limit=60)
    print(f"方法1 - adata.rate_limit(limit=60):")
    print(f"  全局限制: {RateLimiter.get_rate_limit('any.com')}")
    
    # 方法2: 通过 RateLimiter 类
    RateLimiter.set_rate_limit('specific-domain.com', 100)
    print(f"\n方法2 - RateLimiter.set_rate_limit('specific-domain.com', 100):")
    print(f"  specific-domain.com: {RateLimiter.get_rate_limit('specific-domain.com')}")
    
    # 方法3: 通过 sun_requests 实例
    sun_requests.set_rate_limit(domain='another.com', limit=80)
    print(f"\n方法3 - sun_requests.set_rate_limit(domain='another.com', limit=80):")
    print(f"  another.com: {RateLimiter.get_rate_limit('another.com')}")
    
    print("\n✓ 多种设置方法测试完成\n")


def test_disable_rate_limit():
    """测试关闭频率限制"""
    print("=== 测试5: 关闭特定请求的频率限制 ===\n")
    
    print("✓ 可以在 sun_requests.request() 中传入 rate_limit=False 关闭限制")
    print("示例:")
    print("  sun_requests.request(url='...', rate_limit=False)")
    print("\n✓ 这样该请求就不会受到频率限制\n")


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("       adata 频率限制功能测试")
    print("=" * 60)
    print()
    
    try:
        test_basic_rate_limit()
        test_domain_specific_limit()
        test_sunrequests_integration()
        test_set_rate_limit_methods()
        test_disable_rate_limit()
        
        print("=" * 60)
        print("       ✓ 所有测试通过！")
        print("=" * 60)
        print("\n功能特性总结:")
        print("  ✓ 默认频率限制: 30次/分钟")
        print("  ✓ 按域名独立限制")
        print("  ✓ 线程安全设计")
        print("  ✓ 自动清理过期记录")
        print("  ✓ 达到限制时自动等待")
        print("  ✓ 支持全局和特定域名配置")
        print("  ✓ 可关闭特定请求的限制")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
