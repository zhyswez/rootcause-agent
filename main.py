import os
import sys
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END

# 添加项目根目录到path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from state.workflow_state import RootCauseState
from agents.alert_aggregator import alert_aggregator_node
from agents.log_analyzer import log_analyzer_node
from agents.graph_reasoner import graph_reasoner_node
from agents.report_writer import report_writer_node
from utils.logger import logger

load_dotenv()

def build_workflow() -> StateGraph:
    workflow = StateGraph(RootCauseState)

    workflow.add_node("alert_aggregator", alert_aggregator_node)
    workflow.add_node("log_analyzer", log_analyzer_node)
    workflow.add_node("graph_reasoner", graph_reasoner_node)
    workflow.add_node("report_writer", report_writer_node)

    workflow.set_entry_point("alert_aggregator")
    workflow.add_edge("alert_aggregator", "log_analyzer")
    workflow.add_edge("log_analyzer", "graph_reasoner")

    # 长链推理的循环：reason -> analyze 或 结束
    def should_continue(state: RootCauseState):
        if state.get("final_root_cause"):
            return "report_writer"
        else:
            return "log_analyzer"  # 用新信息再次分析

    workflow.add_conditional_edges(
        "graph_reasoner",
        should_continue,
        {
            "report_writer": "report_writer",
            "log_analyzer": "log_analyzer",
        }
    )
    workflow.add_edge("report_writer", END)

    return workflow.compile()

def run_demo():
    demo_alerts = [
        {"id": 1, "service": "payment", "message": "HTTP timeout calling inventory", "severity": "critical"},
        {"id": 2, "service": "payment", "message": "DB connection pool exhausted", "severity": "critical"},
        {"id": 3, "service": "inventory", "message": "Slow query on stock table", "severity": "warning"},
        {"id": 4, "service": "payment", "message": "Circuit breaker opened for inventory", "severity": "critical"},
        {"id": 5, "service": "api-gateway", "message": "Upstream timeout", "severity": "warning"},
    ]

    app = build_workflow()
    logger.info("开始多Agent根因分析...")
    # 设置递归限制，防止无限循环
    result = app.invoke(
        {"raw_alerts": demo_alerts, "iteration_count": 0, "reasoning_chain": []},
        {"recursion_limit": 25}
    )
    print("\n========== 最终分析报告 ==========")
    print(result.get("final_report", "未生成报告"))

if __name__ == "__main__":
    run_demo()