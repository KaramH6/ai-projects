import os
import requests
from langchain_core.tools import tool
from src.htu_rag.retrieval import retrieve_context 
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from pydantic import SecretStr
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

load_dotenv()

@tool
def search_documents(query: str) -> str:
    """
    Search the indexed knowledge base for university policy information relevant to the query.
    Always use this tool first before attempting to answer policy questions.
    """
    try:
        retrieved_chunks = retrieve_context(query=query, top_k=4)
        
        if not retrieved_chunks:
            return "NO_RESULTS: No matching documents found for this query."
        
        # Smarter parsing: handle lists of dictionaries
        if isinstance(retrieved_chunks, list):
            stringified_chunks = []
            for item in retrieved_chunks:
                if isinstance(item, dict):
                    # Tries common keys where your text might be stored, or falls back to stringifying the dict
                    text = item.get("text") or item.get("content") or item.get("document") or str(item)
                    stringified_chunks.append(text)
                else:
                    # If it's already a string, just append it
                    stringified_chunks.append(str(item))
            
            combined_context = "\n\n---\n\n".join(stringified_chunks)
        else:
            combined_context = str(retrieved_chunks)
            
        return combined_context

    except Exception as e:
        return f"ERROR: Search failed: {str(e)}"


@tool
def file_github_issue(title: str, body: str) -> dict:
    """
    File a GitHub issue documenting a gap found in the knowledge base.
    Only use this if the search_documents tool genuinely does not answer the question.
    """
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        return {"status": "ERROR", "detail": "GITHUB_TOKEN environment variable is missing."}

    url = "https://api.github.com/repos/KaramH6/ai-projects/issues"
    
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    payload = {
        "title": title,
        "body": body
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        
        # 201 Created is the success code for POSTing an issue
        if response.status_code == 201:
            issue_url = response.json().get("html_url")
            return {"status": "SUCCESS", "detail": f"Issue created successfully at {issue_url}"}
        else:
            return {"status": "ERROR", "detail": f"GitHub API error: {response.status_code} - {response.text}"}
            
    except Exception as e:
        return {"status": "ERROR", "detail": f"Request failed: {str(e)}"}


llm = ChatOpenAI(
    base_url=os.getenv("FOUNDRY_ENDPOINT"),
    api_key=SecretStr(os.getenv("DEEPSEEK_FOUNDRY_API_KEY") or ""),
    model=os.getenv("DEEPSEEK_FOUNDRY_DEPLOYMENT") or "default-model",
    temperature=0.1
)

system_prompt = (
    "You are an HTU university policy assistant. Always search the documents first. "
    "Only file a GitHub issue if the search genuinely doesn't answer the question."
)

# Initialize the checkpointer
memory = MemorySaver()

# Create the Agent with an interrupt before ANY tool runs
agent_executor = create_react_agent(
    llm, 
    tools=[search_documents, file_github_issue],
    checkpointer=memory,
    interrupt_before=["tools"] 
)

if __name__ == "__main__":
    print("=== HTU Agent: Human-in-the-Loop Execution ===")
    
    # Thread ID tracks this specific conversation in the checkpointer
    thread_id = "test_thread_3" # this gets changed for each new conversation to maintain context (i changed it 1/2/3 times to test)
    
    from langchain_core.runnables import RunnableConfig
    config: RunnableConfig = {"configurable": {"thread_id": thread_id}}
    
    query = "Is there a policy on bringing pet dragons to campus? If not, file an issue."
    print(f"\nUser Query: {query}")
    print(f"Active Thread: {thread_id}\n")

    # Inject system prompt and user query
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=query)
    ]

    # Start the agent stream
    for event in agent_executor.stream({"messages": messages}, config):
        if "agent" in event:
            print("Agent is thinking...")
    
    # Keep the script running in a loop until the agent finishes
    while True:
        state = agent_executor.get_state(config)
        next_node = state.next
        
        # If there is no next node, the agent has finished its final answer
        if not next_node:
            print("\n--- Final Answer ---")
            print(state.values["messages"][-1].content)
            break # Exit the loop and end the script
        
        # If it paused for a tool call
        if next_node[0] == "tools":
            last_message = state.values["messages"][-1]
            tool_calls = last_message.tool_calls
            
            for tool_call in tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]
                
                # Gate the GitHub issue tool
                if tool_name == "file_github_issue":
                    print(f"\n WARNING: Agent wants to execute: {tool_name}")
                    print(f"Arguments: {tool_args}")
                    print("\nChoose an action:")
                    print("1. Approve (Run as is)")
                    print("2. Reject (Cancel the tool call)")
                    print("3. Edit (Change the issue title before running)")
                    
                    choice = input("\nEnter 1, 2, or 3: ")
                    
                    if choice == "1":
                        print("\n Approved. Resuming execution...")
                        for event in agent_executor.stream(None, config):
                            pass
                        
                    elif choice == "2":
                        print("\n Rejected. Instructing agent to abort.")
                        rejection_message = ToolMessage(
                            tool_call_id=tool_call["id"],
                            content="User rejected the action. Do not file the issue. Explain that permission was denied.",
                            name=tool_name
                        )
                        agent_executor.update_state(config, {"messages": [rejection_message]}, as_node="tools")
                        for event in agent_executor.stream(None, config):
                            pass
                        
                    elif choice == "3":
                        print("\n Editing mode.")
                        new_title = input("Enter the new title for the issue: ")
                        last_message.tool_calls[0]["args"]["title"] = new_title
                        agent_executor.update_state(config, {"messages": [last_message]})
                        
                        print(f"\nTitle updated to: '{new_title}'. Resuming execution...")
                        for event in agent_executor.stream(None, config):
                            pass
                        
                else:
                    # Auto-approve safe tools like search_documents
                    print(f"\nAuto-approving non-destructive tool: {tool_name}")
                    for event in agent_executor.stream(None, config):
                        pass