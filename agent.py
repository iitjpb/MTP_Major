from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableLambda
from langchain_community.llms import Ollama

llm = Ollama(model="llama3.2")  # or your custom tag

# Step 1: Person Agent
def person_step(state):
    print("in person_step")
    prompt = "I'm delayed due to a flight issue and need to reschedule my 3PM meeting."
    try:
        response = llm.invoke(prompt)
        print("DEBUG (person response):", response)
        return {"message": response or "I'm delayed. Can we reschedule?"}
    except Exception as e:
        print("ERROR in person_step:", e)
        return {"message": "Error from person."}

# Step 2: Office Agent
def office_step(state):
    print("in office_step")
    print("DEBUG (state):", state)
    message = state.get("message", "NO MESSAGE ❌")

    prompt = f"""
    You are the office agent.

    You received this message:
    {message}

    Please suggest a new meeting time and confirm it politely.
    """
    try:
        response = llm.invoke(prompt)
        print("DEBUG (office response):", response)
        return {"message": response}
    except Exception as e:
        print("ERROR in office_step:", e)
        return {"message": "Error from office agent."}

# Create the LangGraph
graph = StateGraph(dict)
graph.add_node("person", RunnableLambda(person_step))
graph.add_node("office", RunnableLambda(office_step))
graph.set_entry_point("person")           # ✅ Critical line!
graph.add_edge("person", "office")
graph.add_edge("office", END)

runnable = graph.compile()

# Invoke the graph
final_state = runnable.invoke({})

# Final output
print("\n📬 Final Output from Office Agent:")
if final_state and "message" in final_state:
    print(final_state["message"])
else:
    print("⚠️ No message found. Final state:", final_state)
