from dotenv import load_dotenv
import os

# Try loading from explicit path
load_dotenv(dotenv_path=r"D:\Syed Abdul  Basit\Projects\Omni AI\omniAI-backend\.env")

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
print(f"API KEY LOADED: {'YES' if OPENROUTER_API_KEY else 'NOT FOUND'}")