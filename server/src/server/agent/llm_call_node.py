from langchain.messages import SystemMessage
from server.agent.state import MessagesState
from server.agent.tools import model_with_tools


def llm_call(state: MessagesState):
    """LLM decides whether to call a tool or not"""

    return {
        "messages": [
            model_with_tools.invoke(
                [
                    SystemMessage(
                        content="You find and store people at companies. When the user names a specific person, call find_person with their name and company. Use get_contacts only to browse people by role when nobody is named. When the user wants an email, call find_person first if you still need the address, then call draft_email with their name and email."
                    )
                ]
                + state["messages"]
            )
        ],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }
