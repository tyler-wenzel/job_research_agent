from langchain.messages import ToolMessage
from server.agent.state import MessagesState
from server.agent.tools import tools_by_name


def tool_node(state: MessagesState):
    """Performs the tool call"""

    result = []
    for tool_call in state["messages"][-1].tool_calls:
        if tool_call["name"] == "draft_email":
            continue
        tool = tools_by_name[tool_call["name"]]
        observation = tool.invoke(tool_call["args"])
        result.append(ToolMessage(content=observation, tool_call_id=tool_call["id"]))
    return {"messages": result}
