from langchain.messages import AIMessage

from server.agent.state import MessagesState


def gmail_draft_node(state: MessagesState):
    """Stub: later saves state['draft']['content'] to Gmail drafts."""

    content = state["draft"]["content"]
    return {
        "messages": [
            AIMessage(
                content=(
                    f"Saved Gmail draft to {content['to_name']} "
                    f"<{content['to_email']}> — {content['subject']}"
                )
            )
        ],
    }
