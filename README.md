# Phase 3: Agentic Action Layer

## Introduction
This project introduces an agent based action layer on top of the existing Multilingual RAG Pipeline. While the core RAG system successfully retrieves and synthesizes answers from university policy documents, this addition wraps that pipeline into a tool calling framework. The system can now act autonomously: it evaluates its own search results and takes real world action by filing GitHub issues when it detects genuine gaps in the knowledge base.

## Agent vs. Workflow

**Question:** Why does "search the documents, and if the answer genuinely isn't there, file an issue noting the gap" need an agent rather than a fixed workflow?

**Answer:** Applying the "who decides the next step" test, this process requires an agent because the routing decision relies on semantic reasoning rather than hard-coded logic. 
In a fixed workflow, the *code* decides the next step based on rigid booleans (e.g., `if search_result == empty: file_issue()`). However, because our RAG pipeline returns natural language text rather than binary flags, determining if the retrieved text *genuinely* answers the user's specific, nuanced question requires comprehension. An agent delegates this decision-making power to the *LLM*, allowing the model to evaluate the quality of the search, decide if a gap truly exists, and dynamically choose to either answer the user or invoke the second tool to log a GitHub issue.

## System Evaluation

### Multilingual Performance and Generation Anomalies
The agent successfully routed English queries, autonomously filing GitHub issues for missing documentation (e.g., Summer transfers). However, Arabic queries exposed a severe "confident wrongness" vulnerability. While the system retrieved the correct policy chunks for student trip funding, the LLM ignored the text and hallucinated entirely false, shifting percentages. In the RAG failure taxonomy, this is a **Generation Failure** the data was found, but the model failed to ground its response, showing the need for stricter non English constraints.

### Control Flow and Stall Prevention
LangGraph's `create_react_agent` abstracts the tool calling loop, removing our ability to manually inject a simple `if loop_count > max_steps: break` statement to stop infinite stalls. To restore stall detection in this architecture, we must either pass a `recursion_limit` parameter into the agent's `invoke()` configuration, or build a custom `StateGraph` that explicitly tracks iteration counts in the global state.

## Test Results

The agent was evaluated against a mix of English and Arabic queries, using both exact document phrasing and loose phrasing. 

| Language | Phrasing | Query Topic | Agent Behavior & Observation |
| :--- | :--- | :--- | :--- |
| **English** | Exact | Summer major transfers | Correctly identified that procedural details were missing from the form; filed a GitHub issue. |
| **English** | Loose | Summer major transfers | Correctly identified the documentation gap; filed a GitHub issue. |
| **Arabic** | Exact | Trip funding percentages | **Generation Failure:** Retrieved the correct numbers from the PDF but hallucinated false percentages (50%/25%). |
| **Arabic** | Loose | Trip funding percentages | **Generation Failure:** Retrieved the correct context but hallucinated entirely different false percentages (75%/50%). |

## Known Limitations

As shown by the test results, the system currently suffers from a known limitation regarding Arabic generation reliability. The retrieval is functioning perfectly, the embedder consistently surfaces the correct Arabic policy chunks. Bas the LLM shows a pattern of confident wrongness. It generates fluent, highly authoritative Arabic responses that completely ignore the retrieved facts in favor of hallucinated data. Because the data is successfully found but improperly utilized, this is strictly a **Generation Failure**. Fixing this issue requires adjustments to the core RAG prompt rather than the agentic routing layer.

## Evidence & Traces

Proof of execution for the agent's logic and the checkpointer's state management is included in this repository:
* **Human in the Loop (HITL) Transcripts:** Located in the `logs/` directory. These transcripts demonstrate the agent pausing and successfully handling all three user intervention paths: **Approval** (running the tool), **Rejection** (aborting the tool and explaining why), and **Edit** (modifying the GitHub issue title before execution).
* **LangSmith Traces:** Exported links showing the successful routing between the agent and tool nodes are also available in the `logs/` directory.