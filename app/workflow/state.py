from typing import TypedDict, Annotated, Sequence
import operator
from langchain_core.messages import BaseMessage

class AgentState(TypedDict):
    # The list of messages in the conversation (keeps track of steps)
    messages: Annotated[Sequence[BaseMessage], operator.add]
    
    # Specific attributes we want to pass around our multi-agent graph
    objective: str
    code_draft: str
    tests_draft: str
    review_feedback: str
    is_approved: bool
    iterations: int  # safety counter against infinite loops
