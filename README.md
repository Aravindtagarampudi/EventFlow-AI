# EventFlow AI

An AI-powered event management system designed to simplify event planning, vendor selection, enquiry management, and approval workflows.

## Overview

EventFlow AI combines AI-assisted workflows with a Telegram bot and a Streamlit dashboard to manage event planning activities.

## Features

- Event information collection and management
- AI-assisted event planning workflows
- Vendor discovery and selection
- Vendor enquiry draft generation
- Customer approval workflows
- Quotation and negotiation workflow support
- Telegram bot interface
- Streamlit dashboard for monitoring event data
- Analytics and workflow status visualization

## Technology Stack

- Python
- LangChain
- LangGraph
- Groq LLM API
- Telegram Bot API
- Streamlit
- Plotly
- Pandas
- Pydantic
- Google Sheets integration components

## Project Structure

    EventFlow-AI/
    +-- agents/
    +-- config/
    +-- services/
    +-- workflows/
    +-- dashboard/
    ¦   +-- dashboard.py
    ¦   +-- requirements.txt
    ¦   +-- README.md
    +-- data/
    +-- app.py
    +-- requirements.txt
    +-- .gitignore

## Installation

1. Clone the repository.

2. Create a virtual environment:

    python -m venv .venv

3. Activate it on Windows:

    .venv\Scripts\activate

4. Install dependencies:

    pip install -r requirements.txt

5. Install dashboard dependencies:

    pip install -r dashboard/requirements.txt

6. Create a .env file in the project root with:

    GROQ_API_KEY=your_groq_api_key
    TELEGRAM_BOT_TOKEN=your_telegram_bot_token

Never upload your actual .env file or API credentials.

## Run the Telegram Bot

    python app.py

## Run the Streamlit Dashboard

    streamlit run dashboard/dashboard.py

Open http://localhost:8501 in your browser.

## Demo Notice

This project currently uses fictional demonstration vendor records. Vendor enquiries and booking workflows are not connected to real vendors. No real vendor messages or bookings should be assumed.

## Future Improvements

- Complete Gmail integration
- Google Sheets data synchronization
- Persistent conversational memory
- Retrieval-Augmented Generation (RAG)
- Enhanced multi-agent orchestration
- Production-ready vendor communication and booking workflows

## Author

Developed as an AI-powered event management portfolio project.
