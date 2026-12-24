"""Agents, tasks and crew for the multi-agent flight finder."""

import datetime
import os

from crewai import LLM, Agent, Crew, Task
from dotenv import load_dotenv

load_dotenv()  # reads .env (OLLAMA_MODEL, BROWSERBASE_API_KEY) for both CLI and Streamlit

from tools import browserbase, kayak  # noqa: E402

# ---------- 1) Define LLM (served locally by Ollama) ----------
# Set OLLAMA_MODEL in .env to change the model (default: deepseek-r1).
# The "ollama/" prefix is REQUIRED: without it CrewAI assumes an OpenAI model and
# fails with "Failed to connect to OpenAI API". We add it automatically if missing.
MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip()
if not MODEL.startswith("openai/"):
    MODEL = f"openai/{MODEL}"   # "openai/" tells CrewAI to use its native OpenAI client

llm = LLM(
    model=MODEL,
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.2,
)
# ---------- 2) Flight Search Agent ----------
flights_agent = Agent(
    role="Flight Search Agent",
    goal="Find and compare flights based on user preferences.",
    backstory="""I specialize in searching for flights, providing
                 options based on price, duration, and availability.""",
    tools=[kayak, browserbase],
    allow_delegation=False,
    llm=llm,
)
search_task = Task(
    description=(
        "Search flights according to criteria {request}. Current year: {current_year}"
    ),
    expected_output="""
        Here are our top 5 flights from San Francisco to New York on 21st September 2024:
        1. Delta Airlines: Departure: 21:35, Arrival: 03:50,
        Duration: 6 hours 15 minutes, Price: $125,
        """,
    agent=flights_agent,
)

# ---------- 3) Summarisation Agent ----------
summarize_agent = Agent(
    role="Summarization Agent",
    goal="Summarise text while preserving key details and clarity.",
    backstory="""I specialize in summarizing content efficiently,
                 extracting essential information while maintaining coherence.""",
    allow_delegation=False,
    llm=llm,
)
summarization_task = Task(
    description="Summarise the raw search results",
    expected_output="""
        Here are our top 5 picks from SF to New York on 21st September 2024:
        1. Delta Airlines:
            - Departure: 21:35
            - Arrival: 03:50
            - Duration: 6 hours 15 minutes
            - Price: $125
            - Booking: [Delta Airlines](https://www.kayak.com/)
            ...
        """,
    agent=summarize_agent,
    context=[search_task],
)

# ---------- 6) Setup Crew ----------
crew = Crew(
    agents=[flights_agent, summarize_agent],
    tasks=[search_task, summarization_task],
    max_rpm=100,
    verbose=True,
    planning=True,
    planning_llm=llm,
)


# ---------- 7) Kickoff ----------
def find_flights(request: str):
    """Run the crew, e.g. find_flights('flights from SF to New York on November 5th')."""
    return crew.kickoff(
        inputs={
            "request": request,
            "current_year": datetime.date.today().year,
        }
    )


if __name__ == "__main__":
    result = find_flights("flights from SF to New York on November 5th")
    print(result)