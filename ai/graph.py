"""Optional LangGraph orchestration of the bounded assistant."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from ai.agent import answer

class State(TypedDict, total=False):
    question:str
    result:dict

def build_graph(db_path, model=None, retriever=None):
    def execute(state):
        kwargs={"retriever":retriever} if retriever else {}
        return {"result":answer(state["question"],db_path,model,**kwargs)}
    graph=StateGraph(State)
    graph.add_node("governed_answer",execute)
    graph.add_edge(START,"governed_answer")
    graph.add_edge("governed_answer",END)
    return graph.compile()
