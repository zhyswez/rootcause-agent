from utils.logger import logger

# 模拟服务拓扑（实际可连Neo4j）
SERVICE_GRAPH = {
    "payment": {"upstream": ["api-gateway"], "downstream": ["inventory", "fraud-check"], "dependencies": ["mysql-payment", "redis-cart"]},
    "inventory": {"upstream": ["payment"], "downstream": ["mysql-inventory"], "dependencies": []},
    "api-gateway": {"upstream": [], "downstream": ["payment", "user-service"]},
    "fraud-check": {"upstream": ["payment"], "downstream": []},
}

def query_topology(service_names):
    """根据服务名查询上下游拓扑"""
    logger.info(f"查询拓扑: {service_names}")
    upstream = []
    downstream = []
    dependencies = []
    for svc in service_names:
        info = SERVICE_GRAPH.get(svc, {})
        upstream.extend(info.get("upstream", []))
        downstream.extend(info.get("downstream", []))
        dependencies.extend(info.get("dependencies", []))
    return {
        "upstream": list(set(upstream)),
        "downstream": list(set(downstream)),
        "dependencies": list(set(dependencies)),
    }