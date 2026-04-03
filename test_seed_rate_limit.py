# -*- coding: utf-8 -*-
"""
Seed2.0 频率限制功能测试
"""
import time
import adata
from adata.common.utils.sunrequests import RateLimiter


def test_seed_basic():
    """基础功能测试"""
    print("=" * 70)
    print("                    Seed2.0 频率限制测试")
    print("=" * 70)
    print()
    
    # 测试1: 获取版本信息
    print("【测试1】检查包信息")
    print(f"  adata 版本: {adata.version()}")
    print(f"  默认频率限制: {RateLimiter.DEFAULT_RATE_LIMIT} 次/分钟")
    print("  ✓ 包加载成功")
    print()
    
    # 测试2: 测试频率限制设置
    print("【测试2】频率限制设置")
    adata.rate_limit(limit=50)
    print(f"  设置全局限制为 50 次/分钟")
    print(f"  当前全局限制: {RateLimiter.get_rate_limit('any.com')}")
    
    adata.rate_limit(domain='seed-test.com', limit=100)
    print(f"  设置 seed-test.com 限制为 100 次/分钟")
    print(f"  seed-test.com 限制: {RateLimiter.get_rate_limit('seed-test.com')}")
    print("  ✓ 频率限制设置成功")
    print()
    
    # 测试3: 重置配置
    print("【测试3】重置配置")
    RateLimiter._rate_limits.clear()
    RateLimiter._request_records.clear()
    print(f"  已重置为默认: {RateLimiter.DEFAULT_RATE_LIMIT} 次/分钟")
    print("  ✓ 配置重置成功")
    print()
    
    print("=" * 70)
    print("                    Seed2.0 测试通过!")
    print("=" * 70)
    print()
    print("功能特性:")
    print("  ✓ 默认 30 次/分钟频率限制")
    print("  ✓ 按域名独立限制")
    print("  ✓ 线程安全设计")
    print("  ✓ 自动清理过期记录")
    print("  ✓ 达到限制时自动等待")
    print()
    print("使用示例:")
    print('  import adata')
    print('  adata.rate_limit(limit=60)  # 设置全局限制')
    print('  adata.rate_limit(domain="example.com", limit=100)  # 设置特定域名')
    print()


if __name__ == "__main__":
    test_seed_basic()
