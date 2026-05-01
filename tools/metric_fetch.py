import random
from utils.logger import logger

def fetch_metrics_for_services(services):
    """模拟从Prometheus/云监控拉取实时指标"""
    logger.info(f"模拟拉取指标: {services}")
    metrics = {}
    for svc in services:
        # CPU、内存、错误率、网络延迟等
        metrics[svc] = {
            "cpu_usage_percent": random.uniform(10, 95),
            "mem_usage_percent": random.uniform(20, 90),
            "error_rate_5xx": random.uniform(0, 0.8),
            "p99_latency_ms": random.randint(50, 5000),
        }
    return metrics