import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from state.workflow_state import RootCauseState
from tools.neo4j_driver import query_topology
from tools.metric_fetch import fetch_metrics_for_services
from prompts.agent_prompts import GRAPH_REASONER_PROMPT
from utils.logger import logger

model = ChatOpenAI(model_name="gpt-4.1", temperature=0)
MAX_ITERATIONS = 5  # 防止无限循环

def graph_reasoner_node(state: RootCauseState) -> RootCauseState:
    iteration = state.get("iteration_count", 0) + 1
    state["iteration_count"] = iteration
    entities = state.get("anomaly_entities", [])
    if not entities:
        state["final_root_cause"] = "无异常实体，无法推理"
        return state

    # 获取拓扑信息
    topology = query_topology(entities)
    state["topology_data"] = topology

    # 根据推理链可能用到的新实体，拉取实时指标
    all_entities = list(set(entities + topology.get("upstream", []) + topology.get("downstream", [])))
    metrics = fetch_metrics_for_services(all_entities)
    state["live_metrics"] = metrics

    chain_history = "\n".join(state.get("reasoning_chain", []))

    prompt = f"""当前迭代: {iteration}
历史推理步骤:
{chain_history}

当前异常实体: {entities}
拓扑邻居（上游/下游）: {topology}
实时指标: {json.dumps(metrics, indent=2)}

请根据以上信息进行多步因果推理。如果已经定位到明确根因，请以 'FINAL: <根因描述>' 结束；否则给出下一步需要关注的服务或组件。注意不要过度循环。
"""
    response = model.invoke([
        SystemMessage(content=GRAPH_REASONER_PROMPT),
        HumanMessage(content=prompt)
    ])
    content = response.content.strip()
    logger.info(f"推理Agent (迭代{iteration}): {content[:200]}...")

    # 记录推理链
    chain = state.get("reasoning_chain", [])
    chain.append(f"[迭代{iteration}] {content}")
    state["reasoning_chain"] = chain

    if "FINAL:" in content:
        root_cause = content.split("FINAL:", 1)[1].strip()
        state["final_root_cause"] = root_cause
        logger.info("推理收敛，根因已确定")
    elif iteration >= MAX_ITERATIONS:
        # 强制结束：让模型用最后一次总结
        summary_prompt = f"根据以下推理链总结最可能的根因：\n{chr(10).join(chain)}"
        summary_resp = model.invoke([
            SystemMessage(content="你是SRE专家，请给出最终根因。"),
            HumanMessage(content=summary_prompt)
        ])
        state["final_root_cause"] = summary_resp.content.strip()
        logger.info("达到最大迭代次数，强制总结根因")
    # 否则 state 中 final_root_cause 保持 None，会触发循环重新分析

    return state