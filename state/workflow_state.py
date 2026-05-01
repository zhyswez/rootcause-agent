from typing import TypedDict, List, Optional, Any

class RootCauseState(TypedDict):
    raw_alerts: List[dict]               # 原始告警列表
    clustered_alerts: Optional[Any]      # 聚合后的告警簇
    anomaly_entities: Optional[List[str]] # 异常实体（服务名、DB等）
    live_metrics: Optional[dict]         # 实时抓取的指标
    topology_data: Optional[dict]        # 拓扑邻域信息
    reasoning_chain: List[str]           # 多步推理记录
    final_root_cause: Optional[str]      # 最终根因
    final_report: Optional[str]          # 最终报告
    iteration_count: int                 # 推理迭代次数