# Smartsheet AI TPM Agent

An AI-powered project management agent built with the Claude API and Smartsheet.

## What it does
- Reads live project data from a Smartsheet export
- Analyzes project health and produces a RAG status (Red/Amber/Green)
- Identifies top 3 risks with mitigation actions
- Drafts a stakeholder status email automatically
- Generates owner-specific reminder messages for blocked and at-risk tasks

## Tech stack
- Python 3
- Claude API (Anthropic)
- Pandas
- Smartsheet (Excel export)

## How to run

1. Clone this repo
2. Create a virtual environment:
   python3 -m venv venv
   source venv/bin/activate
3. Install dependencies:
   pip install anthropic pandas openpyxl python-dotenv
4. Add your Claude API key in a .env file:
   ANTHROPIC_API_KEY=your-key-here
5. Export your Smartsheet as Excel and save as MCP_Project_Plan.xlsx
6. Run the agent:
   python agent.py

## Sample output
- Project RAG status with justification
- Top 3 risks with owner and mitigation action
- Draft stakeholder email ready to send
- Individual Slack-style reminders per owner for blocked/at-risk tasks

## Built by
Pooja Sonawane - Sr. Technical Program Manager
