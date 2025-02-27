from langchain_community.tools import DuckDuckGoSearchRun

# Search tool 
def search_duckduckgo(query: str):
    """Performs a DuckDuckGo search using LangChain's tool."""
    search = DuckDuckGoSearchRun()
    return search.invoke(query)
