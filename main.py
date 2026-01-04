from src.graph import app

# 1. Define Input
initial_state = {
    "dataset_path": "data/messy_data.csv"
}

# 2. Run the AI
print("🚀 Agentic Data Steward Launched...")
final_state = app.invoke(initial_state)

# 3. Report
print("\n✅ PROCESS COMPLETE!")
print("\n--- 📝 FINAL AUDIT LOG ---")
if "audit_log" in final_state:
    for entry in final_state["audit_log"]:
        print(f"- {entry}")