from langchain_groq import ChatGroq
from config.settings import GROQ_API_KEY

if not GROQ_API_KEY:
    raise ValueError("Groq API key is missing. Check your .env file.")

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    api_key=GROQ_API_KEY
)

print("EventFlow AI LLM initialized successfully!")