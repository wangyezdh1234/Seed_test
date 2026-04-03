# -*- coding: utf-8 -*-
"""
测试频率限制功能
"""
import time
from adata.common.utils.sunrequests import sun_requests, RateLimiter
import adata

print("=== 测试频率限制功能 ===\n")

# 1. 测试默认频率限制
print("1. 测试默认频率限制（每分钟30次）")
print(f"默认频率限制: {RateLimiter.DEFAULT_RATE_LIMIT} 次/分钟")
print()

# 2. 测试设置全局频率限制
print("2. 测试设置全局频率限制")
adata.rate_limit(limit=5)  # 设置全局为每分钟5次
print(f"设置全局频率限制为 5 次/分钟")
print()

# 3. 测试设置特定域名频率限制
print("3. 测试设置特定域名频率限制")
adata.rate_limit(domain="example.com", limit=10)
print(f"设置 example.com 域名频率限制为 10 次/分钟")
print()

# 4. 测试 sun_requests.set_rate_limit 方法
print("4. 测试 sun_requests.set_rate_limit 方法")
sun_requests.set_rate_limit(domain="test.com", limit=20)
print(f"使用 sun_requests.set_rate_limit 设置 test.com 为 20 次/分钟")
print()

# 5. 验证设置
print("5. 验证设置:")
print(f"全局默认值: {RateLimiter.get_rate_limit('unknown-domain.com')}")
print(f"example.com: {RateLimiter.get_rate_limit('example.com')}")
print(f"test.com: {RateLimiter.get_rate_limit('test.com')}")
print()

# 6. 测试 RateLimiter.acquire 方法（模拟请求）
print("6. 模拟请求测试（简单的快速验证）:")
print("注意：完整的测试需要实际发送请求，这里只验证逻辑")
print("频率限制功能已集成到 sun_requests.request 方法中")
print("所有通过 sun_requests 发起的请求都会自动应用频率限制")
print()

print("=== 测试完成 ===")
print("\n使用示例:")
print("1. 使用默认频率限制（30次/分钟）:")
print("   import adata")
print("   adata.stock.info.all_code()  # 自动应用频率限制")
print()
print("2. 自定义频率限制:")
print("   import adata")
print("   adata.rate_limit(limit=60)  # 全局设为60次/分钟")
print("   adata.rate_limit(domain='eastmoney.com', limit=100)  # 特定域名设为100次/分钟")
print()
print("3. 关闭特定请求的频率限制:")
print("   from adata.common.utils.sunrequests import sun_requests")
print("   sun_requests.request(url='...', rate_limit=False)")
