import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from state.workflow_state import RootCauseState
from tools.db_query import query_logs
from tools.metric_fetch import fetch_metrics_for_services
from prompts.agent_prompts import LOG_ANALYZER_PROMPT
from utils.logger import logger

model = ChatOpenAI(model_name="gpt-4.1", temperature=0)

def log_analyzer_node(state: RootCauseState) -> RootCauseState:
    clusters = state.get("clustered_alerts", [])
    if not clusters:
        state["anomaly_entities"] = []
        return state

    # 取第一个簇进行分析（真实场景可并行）
    target_services = clusters[0]
    logger.info(f"日志分析Agent: 分析服务 {target_services}")
    # 调用工具拉取日志和指标（模拟）
    logs_sample = query_logs(target_services, minutes=5)
    metrics_sample = fetch_metrics_for_services(target_services)
    state["live_metrics"] = metrics_sample

    prompt = f"目标服务：{target_services}\n最近5分钟日志样例：{json.dumps(logs_sample, indent=2)}\n实时指标：{json.dumps(metrics_sample, indent=2)}"
    response = model.invoke([
        SystemMessage(content=LOG_ANALYZER_PROMPT),
        HumanMessage(content=prompt)
    ])
    # 提取异常实体列表
    try:
        entities = json.loads(response.content).get("anomaly_entities", target_services)
    except:
        entities = target_services
    state["anomaly_entities"] = entities
    logger.info(f"异常实体识别结果: {entities}")
    return state