import streamlit as st
import pandas as pd
import os
from src.graph import app as agent_app
from src.tools import DATA_CACHE

# 1. Page Config
st.set_page_config(page_title="Agentic Data Steward", layout="wide")

st.title("🤖 Agentic Data Steward")
st.markdown("### I am an AI Agent that cleans your data automatically.")

# 2. File Uploader
uploaded_file = st.file_uploader("Upload a messy CSV file", type=["csv"])

if uploaded_file:
    # Save the file temporarily so the Agent can read it
    temp_path = "temp_uploaded.csv"
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    st.success("File uploaded successfully!")
    
    # Show raw data
    df_raw = pd.read_csv(temp_path)
    st.subheader("Raw Data Preview")
    st.dataframe(df_raw.head())

    # 3. The "Magic" Button
    if st.button("🚀 Start AI Cleaning Agent"):
        
        # RESET MEMORY: Important so it doesn't remember old files
        DATA_CACHE["df"] = None
        
        with st.spinner("The Agents are thinking... (This may take 30 seconds)"):
            
            # --- RUN THE AGENT ---
            initial_state = {"dataset_path": temp_path}
            final_state = agent_app.invoke(initial_state)
            
            # --- DISPLAY RESULTS ---
            st.success("Cleaning Complete!")
            
            # 1. Show the Plan
            st.subheader("🧠 The Agent's Plan")
            for i, step in enumerate(final_state["cleaning_plan"]):
                st.write(f"**{i+1}.** {step}")
            
            # 2. Show the Execution Log (Audit Trail)
            with st.expander("View Detailed Audit Log (What did the AI actually do?)"):
                for log in final_state["audit_log"]:
                    st.text(log)
            
            # 3. Show Final Data
            if DATA_CACHE["df"] is not None:
                st.subheader("✨ Cleaned Data")
                st.dataframe(DATA_CACHE["df"])
                
                # Download Button
                csv = DATA_CACHE["df"].to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Download Clean CSV",
                    data=csv,
                    file_name="clean_data.csv",
                    mime="text/csv",
                )
            else:
                st.error("Something went wrong. No data found in cache.")

# Cleanup temp file
if os.path.exists("temp_uploaded.csv"):
    os.remove("temp_uploaded.csv")