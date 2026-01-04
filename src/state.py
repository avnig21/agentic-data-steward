from typing import TypedDict, List, Optional, Any

class AgentState(TypedDict):
    """
    The 'Memory' of the system.
    This dictionary is passed between every node in the graph.
    """
    
    # --- 1. The Raw Input ---
    dataset_path: str         # Path to the CSV file (e.g., "data/messy.csv")
    
    # --- 2. The Context (Cheap to read) ---
    columns_info: str         # Output of df.info() (String format)
    head_csv: str             # First 5 rows (String format)
    
    # --- 3. The Plan ---
    cleaning_plan: List[str]  # e.g. ["Drop duplicates", "Fill NaNs in Age"]
    current_step: int         # Index tracking (0, 1, 2...)
    
    # --- 4. Execution details (The "Working Memory") ---
    python_code: str          # The code written by the Executor Agent
    code_output: str          # The result/error from running the code
    retry_count: int          # To prevent infinite loops (Self-Healing limit)
    
    # --- 5. The Audit Trail (The "Product") ---
    audit_log: List[str]      # The human-readable explanation of changes