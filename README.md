# Multi-Agent Research System

An AI-powered research automation system that uses multiple AI agents to search the web, extract relevant information, generate structured research reports, and evaluate report quality.

## Overview

The Multi-Agent Research System automates the research process using specialized AI agents and Large Language Models (LLMs).

It combines web search, web scraping, AI-powered report writing, and critical evaluation into a single workflow.

## Key Features

- **AI-powered Web Search:** Uses Tavily to discover relevant online resources.
- **Intelligent Research Agents:** Uses LangChain agents to coordinate research and content extraction.
- **Web Scraping:** Extracts readable content from webpages using BeautifulSoup.
- **Automated Report Generation:** Generates structured research reports using Groq LLMs.
- **AI-based Evaluation:** A Critic chain reviews generated reports and provides scores, strengths, and improvement suggestions.
- **Interactive Interface:** Streamlit provides a user-friendly interface for interacting with the research system.

## System Architecture

1. User enters a research topic.
2. Search Agent searches the web using Tavily.
3. Reader Agent extracts relevant webpage content.
4. Writer Chain generates a structured research report.
5. Critic Chain evaluates the report and provides feedback.
6. The final research output is displayed through Streamlit.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | Agent development and orchestration |
| Groq | LLM inference |
| Tavily | Web search |
| BeautifulSoup | Web scraping |
| Requests | HTTP requests |
| Streamlit | User interface |
| python-dotenv | Environment variable management |

## Project Structure

```text
Multi Agent System/
│
├── app.py
├── agents.py
├── pipeline.py
├── tools.py
├── requirements.txt
├── .gitignore
└── README.md
```
## System Architecture

![Multi-Agent Research System Architecture](assets/system_architecture.png)
