from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
from app.workflow.state import AgentState

def get_coder_llm():
    if settings.MOCK_LLM:
        return None
    return AzureChatOpenAI(
        azure_deployment=settings.AZURE_OPENAI_CHAT_DEPLOYMENT_NAME,
        openai_api_version=settings.AZURE_OPENAI_API_VERSION,
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
        api_key=settings.AZURE_OPENAI_API_KEY,
        temperature=0.2
    )

def coder_agent(state: AgentState) -> dict:
    objective = state.get("objective", "")
    feedback = state.get("review_feedback", "")
    
    if settings.MOCK_LLM:
        if feedback:
            mock_code = f"def implementation():\n    '''Improved based on feedback: {feedback}'''\n    print('Solving: {objective}')\n    return True\n"
        else:
            mock_code = f"def implementation():\n    print('Solving: {objective}')\n    return True\n"
        return {"code_draft": mock_code}

    llm = get_coder_llm()
    system_prompt = "You are a Senior Python Developer. Write clean, production-ready code to fulfill the user's objective. Return ONLY the code, no markdown wrapping."
    
    human_msg = "Objective: {objective}"
    if feedback:
        human_msg += "\n\nPrevious Feedback from Reviewer: {feedback}\n\nPlease update the code to address this."
    
    human_msg += "\n\nProvide the code draft."
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", human_msg)
    ])
    
    chain = prompt | llm
    result = chain.invoke({"objective": objective, "feedback": feedback})
    
    return {"code_draft": result.content.strip("`").strip().removeprefix("python").strip()}
