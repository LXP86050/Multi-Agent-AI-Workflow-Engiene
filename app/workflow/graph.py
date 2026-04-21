from langgraph.graph import StateGraph, END
from app.workflow.state import AgentState
from app.agents.coder import coder_agent
from app.agents.tester import tester_agent
from app.agents.reviewer import reviewer_agent
import logging

logger = logging.getLogger(__name__)

def should_continue(state: AgentState):
    """Return the next node to execute."""
    if state.get("is_approved", False):
        return "end"
    
    # Safety breakout
    if state.get("iterations", 0) > 3:
        logger.warning("Max iterations reached, forcing end.")
        return "end"
        
    return "coder"

# Define the graph
workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("coder", coder_agent)
workflow.add_node("tester", tester_agent)
workflow.add_node("reviewer", reviewer_agent)

# Set entry point
workflow.set_entry_point("coder")

# Add edges
workflow.add_edge("coder", "tester")
workflow.add_edge("tester", "reviewer")

# Add conditional edges
workflow.add_conditional_edges(
    "reviewer",
    should_continue,
    {
        "end": END,
        "coder": "coder"
    }
)

# Compile
app_graph = workflow.compile()

def run_workflow(objective: str):
    initial_state = {
        "objective": objective,
        "code_draft": "",
        "tests_draft": "",
        "review_feedback": "",
        "is_approved": False,
        "iterations": 0,
        "messages": []
    }
    
    final_state = app_graph.invoke(initial_state)
    return {
        "final_code": final_state.get("code_draft"),
        "final_tests": final_state.get("tests_draft"),
        "review_feedback": final_state.get("review_feedback"),
        "approved": final_state.get("is_approved"),
        "iterations": final_state.get("iterations")
    }
