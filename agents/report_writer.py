from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from state.workflow_state import RootCauseState
from prompts.agent_prompts import REPORT_WRITER_PROMPT
from utils.logger import logger

model = ChatOpenAI(model_name="gpt-4.1", temperature=0.3)

def report_writer_node(state: RootCauseState) -> RootCauseState:
    root_cause = state.get("final_root_cause", "未知")
    chain = state.get("reasoning_chain", [])
    logger.info("报告生成Agent: 整理根因报告...")

    prompt = f"""根因结论: {root_cause}
推理过程:
{chr(10).join(chain)}
原始告警数量: {len(state.get('raw_alerts', []))}"""
    response = model.invoke([
        SystemMessage(content=REPORT_WRITER_PROMPT),
        HumanMessage(content=prompt)
    ])
    state["final_report"] = response.content
    return state