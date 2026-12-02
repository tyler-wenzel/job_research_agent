from langgraph.graph import StateGraph, START, END
from server.agent.state import MessagesState
from server.agent.llm_call_node import llm_call
from server.agent.tool_node import tool_node
from server.agent.end_logic import should_continue
from langchain.messages import HumanMessage
from server.agent.draft_email_node import draft_email_node


agent_builder = StateGraph(MessagesState)

agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("tool_node", tool_node)
agent_builder.add_node("draft_email_node", draft_email_node)


agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges(
    "llm_call", should_continue, ["tool_node", "draft_email_node", END]
)
agent_builder.add_edge("tool_node", "llm_call")
agent_builder.add_edge("draft_email_node", END)

agent = agent_builder.compile()

messages = [
    HumanMessage(content="can you draft an email to linda rodgers from microsoft?")
]
messages = agent.invoke({"messages": messages})
for m in messages["messages"]:
    m.pretty_print()
