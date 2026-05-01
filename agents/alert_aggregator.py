import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from state.workflow_state import RootCauseState
from prompts.agent_prompts import ALERT_AGGREGATOR_PROMPT
from utils.logger import logger

model = ChatOpenAI(model_name="gpt-4.1", temperature=0)

def alert_aggregator_node(state: RootCauseState) -> RootCauseState:
    alerts = state["raw_alerts"]
    logger.info(f"告警聚合Agent: 收到 {len(alerts)} 条告警")
    prompt = f"原始告警：{json.dumps(alerts, indent=2)}"
    response = model.invoke([
        SystemMessage(content=ALERT_AGGREGATOR_PROMPT),
        HumanMessage(content=prompt)
    ])
    # 简单解析：期望返回JSON格式 {"clusters": [["payment","inventory"], ["api-gateway"]]}
    try:
        parsed = json.loads(response.content)
        clusters = parsed.get("clusters", [])
    except:
        # 降级：按服务名简单分组
        clusters = [list(set(a["service"] for a in alerts))]
    state["clustered_alerts"] = clusters
    logger.info(f"告警聚合完成，得到 {len(clusters)} 个簇")
    return state