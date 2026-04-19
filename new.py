from langchain_community.llms import Ollama

#llm = Ollama(model="llama3.2")
llm = Ollama(model="llama3.2:latest")
response = llm.invoke("Inform the office agent about your delayed flight and ask to reschedule the 3PM meeting.")
print(response)
