from typing import Any, Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.agent.llm import invoke_with_fallback
from app.agent.prompts import DECISION_SYSTEM_PROMPT, RESPONSE_PROMPT
from app.agent.tools import build_tools


class AgentDecision(BaseModel):
    tool_name: Literal[
        "LogInteractionTool",
        "EditInteractionTool",
        "HCPInfoTool",
        "SuggestFollowUpTool",
        "InteractionSummaryTool",
    ]
    rationale: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class AgentState(TypedDict, total=False):
    input: str
    decision: dict[str, Any]
    tool_result: dict[str, Any]
    reply: str


def _build_reply(user_input: str, decision: dict[str, Any], tool_result: dict[str, Any]) -> str:
    reply = invoke_with_fallback(
        [
            ("system", RESPONSE_PROMPT),
            (
                "human",
                f"User input: {user_input}\nDecision: {decision}\nTool result: {tool_result}",
            ),
        ],
    )
    return reply.content if hasattr(reply, "content") else str(reply)


def build_agent(db: Session):
    tools = build_tools(db)

    def interpret_input(state: AgentState) -> AgentState:
        decision = invoke_with_fallback(
            [
                ("system", DECISION_SYSTEM_PROMPT),
                ("human", state["input"]),
            ],
            structured_output=AgentDecision,
        )
        return {"decision": decision.model_dump()}

    def execute_tool(state: AgentState) -> AgentState:
        decision = state["decision"]
        tool = tools[decision["tool_name"]]
        arguments = dict(decision.get("arguments", {}))

        if decision["tool_name"] in {"LogInteractionTool", "InteractionSummaryTool"}:
            arguments.setdefault("raw_input", state["input"])
        if decision["tool_name"] == "SuggestFollowUpTool":
            arguments.setdefault("context", state["input"])

        tool_result = tool.invoke(arguments)
        return {"tool_result": tool_result}

    def compose_response(state: AgentState) -> AgentState:
        return {
            "reply": _build_reply(state["input"], state["decision"], state["tool_result"]),
        }

    graph = StateGraph(AgentState)
    graph.add_node("interpret_input", interpret_input)
    graph.add_node("execute_tool", execute_tool)
    graph.add_node("compose_response", compose_response)
    graph.add_edge(START, "interpret_input")
    graph.add_edge("interpret_input", "execute_tool")
    graph.add_edge("execute_tool", "compose_response")
    graph.add_edge("compose_response", END)
    return graph.compile()
