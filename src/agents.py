import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from src.state import AgentState
from dotenv import load_dotenv

load_dotenv()

# --- SETUP THE MODEL ---
# Using Gemini 2.5 Flash for speed and coding capability
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash", 
    temperature=0,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# --- AGENT 1: THE PLANNER ---
# Goal: Analyze metadata and create a list of cleaning steps.
planner_prompt = ChatPromptTemplate.from_template(
    """You are a Senior Data Quality Engineer.
    I will provide you with a dataset summary.
    
    DATASET SUMMARY:
    {columns_info}
    
    SAMPLE DATA:
    {head_csv}
    
    YOUR GOAL:
    Identify 3-5 critical data quality issues (missing values, weird formats, duplicates).
    Return a STRICT Python list of strings, where each string is a task.
    
    EXAMPLE OUTPUT:
    ['Fill missing values in "Age" with median', 'Drop duplicates based on "Email"', 'Convert "Date" column to datetime']
    
    RETURN ONLY THE LIST. NO OTHER TEXT.
    """
)

def plan_cleaning(state: AgentState):
    print("--- 🧠 PLANNER: Analyzing Data ---")
    
    chain = planner_prompt | llm
    response = chain.invoke({
        "columns_info": state["columns_info"], 
        "head_csv": state["head_csv"]
    })
    
    # Parse the string response into a real Python list
    try:
        # Use eval safely since we asked for a strict list
        clean_plan = eval(response.content)
        if not isinstance(clean_plan, list):
            raise ValueError("Output is not a list")
    except:
        # Fallback if the LLM chats too much
        print("⚠️ Planner format warning. Defaulting to safe plan.")
        clean_plan = ["Print dataset summary"] 

    return {"cleaning_plan": clean_plan, "current_step": 0}


# --- AGENT 2: THE EXECUTOR ---
# Goal: Write Pandas code for ONE specific step.
executor_prompt = ChatPromptTemplate.from_template(
    """You are a Python Data Expert.
    
    TASK: {current_task}
    
    Your goal is to write a VALID Python code block using Pandas to perform this task.
    
    CONSTRAINTS:
    1. The dataframe is ALREADY loaded as variable `df`.
    2. Do NOT import pandas (it is already imported as `pd`).
    3. Do NOT load the csv (it is already loaded).
    4. Write ONLY the code to transform `df`.
    5. Return ONLY the code. No markdown formatting (no ```python).
    
    INPUT DATA INFO:
    {columns_info}
    """
)

def write_code(state: AgentState):
    # Get the current task from the plan
    task = state["cleaning_plan"][state["current_step"]]
    print(f"--- ✍️ EXECUTOR: Writing code for '{task}' ---")
    
    chain = executor_prompt | llm
    response = chain.invoke({
        "current_task": task,
        "columns_info": state["columns_info"]
    })
    
    # Cleaning the output (removing markdown backticks if Gemini adds them)
    raw_code = response.content
    cleaned_code = raw_code.replace("```python", "").replace("```", "").strip()
    
    return {"python_code": cleaned_code}