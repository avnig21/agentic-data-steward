import os
import google.generativeai as genai
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

# 1. Load Environment
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ Error: GOOGLE_API_KEY not found in .env")
    exit()

print(f"🔑 Key found: {api_key[:10]}...")

# 2. Check Available Models
print("\n--- Checking Models ---")
genai.configure(api_key=api_key)
available_models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]

# Select the best model you have access to
if "models/gemini-2.5-flash" in available_models:
    model_name = "gemini-2.5-flash"
elif "models/gemini-1.5-flash" in available_models:
    model_name = "gemini-1.5-flash"
else:
    model_name = "gemini-pro"

print(f"✅ Selected Model: {model_name}")

# 3. Test LangChain Connection
print(f"\n--- Testing Connection to {model_name} ---")
try:
    llm = ChatGoogleGenerativeAI(
        model=model_name,
        temperature=0,
        google_api_key=api_key
    )
    response = llm.invoke("Say 'System Ready' in 3 words.")
    print(f"🤖 AI Response: {response.content}")
    print("✅ PHASE 1 COMPLETE: Setup is perfect.")
except Exception as e:
    print(f"❌ Connection Failed: {e}")