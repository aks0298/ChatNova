from langgraph.graph import StateGraph,START,END
from typing import TypeDict, Annotated, Any, Dict, List, Tuple
from langchain_core.messages import BaseMessage,HumanMessage
from dotenv import load_dotenv


load_dotenv()


from langchain_groq import ChatGroq

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)