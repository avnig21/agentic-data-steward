import io
import pandas as pd
from langgraph.graph import StateGraph, END
from src.state import AgentState
from src.agents import plan_cleaning, write_code
from src.tools import execute_python_code

# --- NODE 1: THE PROFILER ---
# Reads the file initially to give the Planner a summary
def profiler_node(state: AgentState):
    print("\n--- 📊 STARTING PIPELINE ---")
    dataset_path = state["dataset_path"]
    
    try:
        df = pd.read_csv(dataset_path)
        
        # Create a text summary for the AI
        buffer = io.StringIO()
        df.info(buf=buffer)
        info_str = buffer.getvalue()
        head_str = df.head().to_string()
        
        return {
            "columns_info": info_str,
            "head_csv": head_str,
            "current_step": 0,
            "retry_count": 0,
            "audit_log": []
        }
    except Exception as e:
        print(f"❌ Critical Error loading file: {e}")
        return {"audit_log": [f"Error: {e}"]}

# --- ROUTER LOGIC ---
# Decides where to go next
def router(state: AgentState):
    # 1. Did the code fail?
    if state.get("code_output") == "ERROR":
        if state["retry_count"] < 3:
            return "retry" # Go back to Executor
        else:
            return "skip_step" # Give up on this task

    # 2. Are there more steps in the plan?
    if state["current_step"] < len(state["cleaning_plan"]) - 1:
        return "next_step"
        
    return "finish"

# --- HELPER: INCREMENT STEP ---
def increment_step(state: AgentState):
    return {
        "current_step": state["current_step"] + 1,
        "code_output": "RESET"
    }

# --- BUILDING THE GRAPH ---
workflow = StateGraph(AgentState)

# 1. Add Nodes
workflow.add_node("profiler", profiler_node)
workflow.add_node("planner", plan_cleaning)
workflow.add_node("executor", write_code)
workflow.add_node("tool", execute_python_code)
workflow.add_node("next", increment_step)

# 2. Define the Main Path
workflow.set_entry_point("profiler")
workflow.add_edge("profiler", "planner")
workflow.add_edge("planner", "executor")
workflow.add_edge("executor", "tool")

# 3. Define the Logic (Conditional Edges)
workflow.add_conditional_edges(
    "tool",
    router,
    {
        "retry": "executor",
        "next_step": "next",
        "skip_step": "next",
        "finish": END
    }
)

# 4. Connect the Loop
workflow.add_edge("next", "executor")

# 5. Compile
app = workflow.compile()