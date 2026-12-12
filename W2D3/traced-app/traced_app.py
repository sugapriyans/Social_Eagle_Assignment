from dotenv import load_dotenv
load_dotenv()  # reads .env into environment variables — must run before anything else

from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4o-mini")

prompts = [
    "What is the capital of India? Answer in one word.",
    "Explain what an API is in 1 short sentences.",
    "Write a detailed 20-word explanation of how large language models work.",
]

for i, p in enumerate(prompts, start=1):
    print(f"\n--- Prompt {i}: {p}")
    response = llm.invoke(p)
    print(response.content)