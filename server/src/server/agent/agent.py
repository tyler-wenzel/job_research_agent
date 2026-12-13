from langgraph.graph import StateGraph, START, END
from server.agent.state import DraftApprovalInput, MessagesState
from server.agent.llm_call_node import llm_call
from server.agent.tool_node import tool_node
from server.agent.tool_selection_rf import after_tools, select_tool
from langchain.messages import HumanMessage
from server.agent.draft_email_node import draft_email_node, show_draft
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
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

checkpointer = InMemorySaver()

agent = agent_builder.compile(checkpointer=checkpointer)

messages = []
config = {
    "configurable": {
        "thread_id": "1",
    }
}
graph_input: dict | Command = {"messages": messages}
messages.append(HumanMessage(content=input("What can we help with today? ")))
while True:
    result = agent.invoke(graph_input, config=config)
    for message in result["messages"]:
        message.pretty_print()

    pending = result.get("__interrupt__")
    if not pending:
        break

    status = input(f"{pending[0].value}\n> ")
    feedback = (
        input(f"What is the feedback for the draft?\n> ")
        if status == "revise"
        else None
    )

    interrupt_input: DraftApprovalInput = {
        "status": status,
        "feedback": feedback,
    }

    graph_input = Command(resume=interrupt_input)
