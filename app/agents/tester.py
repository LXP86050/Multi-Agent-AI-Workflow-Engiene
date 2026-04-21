from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
from app.workflow.state import AgentState

def get_tester_llm():
    if settings.MOCK_LLM:
        return None
    return AzureChatOpenAI(
        azure_deployment=settings.AZURE_OPENAI_CHAT_DEPLOYMENT_NAME,
        openai_api_version=settings.AZURE_OPENAI_API_VERSION,
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
        api_key=settings.AZURE_OPENAI_API_KEY,
        temperature=0.2
    )

def tester_agent(state: AgentState) -> dict:
    objective = state.get("objective", "")
    code_draft = state.get("code_draft", "")
    
    if settings.MOCK_LLM:
        mock_tests = f"def test_implementation():\n    assert implementation() == True\n"
        return {"tests_draft": mock_tests}

    llm = get_tester_llm()
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a QA Engineer. Write pytest unit tests for the provided Python code based on the objective. Return ONLY the test code, no markdown wrapping."),
        ("human", "Objective: {objective}\nCode:\n{code_draft}\n\nProvide the tests draft.")
    ])
    
    chain = prompt | llm
    result = chain.invoke({"objective": objective, "code_draft": code_draft})
    
    return {"tests_draft": result.content.strip("`").strip().removeprefix("python").strip()}
