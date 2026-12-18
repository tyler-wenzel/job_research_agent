from langgraph.graph import StateGraph, START, END
from server.agent.state import DraftApprovalInput, MessagesState
from server.agent.llm_call_node import llm_call
from server.agent.tool_node import tool_node
from server.agent.tool_selection_rf import after_tools, select_tool
from langchain.messages import HumanMessage
from server.agent.draft_email_node import draft_email_node, show_draft
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.types import Command
from server.models.outreach import Outreach, OutreachStatus, OutreachType
from server.agent.draft_approval_node import draft_approval_node
from server.agent.gmail_draft_node import gmail_draft_node
from server.agent.redraft_rf import should_redraft

agent_builder = StateGraph(MessagesState)

agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("tool_node", tool_node)
agent_builder.add_node("draft_email_node", draft_email_node)
agent_builder.add_node("show_draft", show_draft)
agent_builder.add_node("draft_approval_node", draft_approval_node)
agent_builder.add_node("gmail_draft_node", gmail_draft_node)


agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges(
    "llm_call", select_tool, ["tool_node", "draft_email_node", END]
)
agent_builder.add_conditional_edges(
    "tool_node", after_tools, ["llm_call", "show_draft"]
)
agent_builder.add_edge("draft_email_node", "show_draft")
agent_builder.add_edge("show_draft", "draft_approval_node")
agent_builder.add_conditional_edges(
    "draft_approval_node",
    should_redraft,
    ["draft_email_node", "gmail_draft_node"],
)
agent_builder.add_edge("gmail_draft_node", END)

checkpointer = InMemorySaver(
    serde=JsonPlusSerializer(
        allowed_msgpack_modules=[Outreach, OutreachStatus, OutreachType]
    )
)

agent = agent_builder.compile(checkpointer=checkpointer)

config = {
    "configurable": {
        "thread_id": "1",
    }
}


def read_turn(prompt: str) -> str | None:
    text = input(prompt).strip()
    if not text or text.lower() in {"quit", "exit"}:
        return None
    return text


user_text = read_turn("What can we help with today? ")
if user_text is None:
    raise SystemExit(0)

graph_input: dict | Command = {"messages": [HumanMessage(content=user_text)]}
printed = 0

while True:
    result = agent.invoke(graph_input, config=config)
    messages = result["messages"]
    for message in messages[printed:]:
        message.pretty_print()
    printed = len(messages)

    pending = result.get("__interrupt__")
    if pending:
        status = input(f"{pending[0].value}\n> ").strip()
        feedback = (
            input("What is the feedback for the draft?\n> ")
            if status == "revise"
            else None
        )
        interrupt_input: DraftApprovalInput = {
            "status": status,
            "feedback": feedback,
        }
        graph_input = Command(resume=interrupt_input)
        continue

    user_text = read_turn("\n> ")
    if user_text is None:
        break
    # The checkpointer already holds this thread. Pass only the new message;
    # the messages reducer appends it, then the graph starts again at llm_call.
    graph_input = {"messages": [HumanMessage(content=user_text)]}
