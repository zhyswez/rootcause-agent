import random
from utils.logger import logger

def query_logs(services, minutes=5):
    """模拟从ES/数据库拉取日志片段"""
    logger.info(f"模拟查询日志: 服务={services}, 时间窗口={minutes}min")
    # 返回虚构的日志样本，突出异常
    samples = []
    for svc in services:
        if svc == "payment":
            samples.append(f"{svc} - timeout connecting to inventory:3306")
            samples.append(f"{svc} - connection pool exhausted for db-write")
        elif svc == "inventory":
            samples.append(f"{svc} - slow query 2.3s: SELECT * FROM stock WHERE ...")
        else:
            samples.append(f"{svc} - upstream request failed after 3 retries")
    return samples