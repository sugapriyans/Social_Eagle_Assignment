from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

prompt = (
    "Give me exactly 5 healthy breakfast ideas. "
    "Format: a numbered list, one line each, no intro or closing text."
)

reply = llm.invoke(prompt)
print(reply.content)