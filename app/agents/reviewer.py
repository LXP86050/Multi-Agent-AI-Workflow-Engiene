from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
from app.workflow.state import AgentState
from pydantic import BaseModel, Field

class ReviewResult(BaseModel):
    is_approved: bool = Field(description="Whether the code and tests meet requirements")
    feedback: str = Field(description="Feedback for the coder if rejected, or approval message")

def get_reviewer_llm():
    if settings.MOCK_LLM:
        return None
    return AzureChatOpenAI(
        azure_deployment=settings.AZURE_OPENAI_CHAT_DEPLOYMENT_NAME,
        openai_api_version=settings.AZURE_OPENAI_API_VERSION,
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
        api_key=settings.AZURE_OPENAI_API_KEY,
        temperature=0.1
    ).with_structured_output(ReviewResult)

def reviewer_agent(state: AgentState) -> dict:
    objective = state.get("objective", "")
    code_draft = state.get("code_draft", "")
    tests_draft = state.get("tests_draft", "")
    iterations = state.get("iterations", 0)
    
    if settings.MOCK_LLM:
        # Prevent infinite loops in mock
        if iterations >= 1:
            return {"is_approved": True, "review_feedback": "Approved! Code and tests look good.", "iterations": iterations + 1}
        else:
            return {"is_approved": False, "review_feedback": "Please add docstrings to the code.", "iterations": iterations + 1}

    llm = get_reviewer_llm()
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an Architect and Code Reviewer. Review the provided code and tests against the objective. Decide if it is approved. If not, provide actionable feedback to the coder. Make sure to reject it if there are no docstrings or if the code looks buggy."),
        ("human", "Objective: {objective}\n\nCode:\n{code_draft}\n\nTests:\n{tests_draft}\n\nProvide your review.")
    ])
    
    chain = prompt | llm
    result: ReviewResult = chain.invoke({
        "objective": objective, 
        "code_draft": code_draft, 
        "tests_draft": tests_draft
    })
    
    return {
        "is_approved": result.is_approved,
        "review_feedback": result.feedback,
        "iterations": iterations + 1
    }
