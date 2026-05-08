import os
import pandas as pd
import anthropic
from datetime import datetime, date
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def load_project_data(filepath):
    df = pd.read_excel(filepath)
    df = df.dropna(how="all")
    return df

def format_snapshot(df):
    overall_progress = 33
    days_to_launch = 42
    overdue_tasks = 2
    ongoing_tasks = 3
    launch_date = "July 6, 2026"

    status_col = next((c for c in df.columns if "status" in c.lower()), None)
    status_counts = df[status_col].value_counts().to_dict() if status_col else {}

    snapshot = f"""PROJECT: MCP Video Product Launch
DATE: {datetime.today().strftime('%B %d, %Y')}

KEY METRICS (from live Smartsheet dashboard):
- Overall Progress: {overall_progress}% complete
- Days to Launch: {days_to_launch} business days remaining
- Launch Date: {launch_date}
- Overdue Tasks: {overdue_tasks}
- Ongoing Tasks: {ongoing_tasks}
- Status breakdown: {status_counts}

FULL TASK LIST:
"""
    snapshot += df.to_string(index=False)
    return snapshot

def run_agent(snapshot):
    system_prompt = """You are an expert Senior Technical Program Manager assistant.
You analyze project data and provide clear, actionable insights.

When given project data, you always respond with exactly three sections:

1. PROJECT STATUS
   - Overall RAG status (Red/Amber/Green) with one sentence justification
   - % complete and days to launch

2. TOP 3 RISKS
   - Each risk on its own line with owner and suggested action

3. STAKEHOLDER EMAIL
   - Subject line
   - Professional 150-word status email ready to send
   - Signed off as: Pooja Sonawane, Sr. TPM"""

    message = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": f"Please analyze this project data and provide your TPM assessment:\n\n{snapshot}"
            }
        ],
        system=system_prompt
    )
    return message.content[0].text

def get_owner_tasks(df):
    owner_col = next((c for c in df.columns if "assigned" in c.lower() or "owner" in c.lower()), None)
    status_col = next((c for c in df.columns if "status" in c.lower()), None)
    task_col = df.columns[0]
    finish_col = next((c for c in df.columns if "finish" in c.lower() or "end" in c.lower()), None)
    priority_col = next((c for c in df.columns if "priority" in c.lower()), None)

    if not owner_col or not status_col:
        return {}

    owner_tasks = {}
    for _, row in df.iterrows():
        owner = str(row.get(owner_col, "")).strip()
        status = str(row.get(status_col, "")).strip()
        task = str(row.get(task_col, "")).strip()
        finish = row.get(finish_col, "") if finish_col else ""
        priority = str(row.get(priority_col, "")).strip() if priority_col else ""

        if not owner or owner in ["nan", "", "None"]:
            continue
        if status in ["Complete", "nan", ""]:
            continue

        if owner not in owner_tasks:
            owner_tasks[owner] = []

        owner_tasks[owner].append({
            "task": task,
            "status": status,
            "finish": finish,
            "priority": priority
        })

    return owner_tasks

def generate_owner_reminders(owner_tasks):
    if not owner_tasks:
        return "No owner tasks found."

    reminders = []
    for owner, tasks in owner_tasks.items():
        task_lines = "\n".join([
            f"  - {t['task']} | Status: {t['status']} | Due: {t['finish']} | Priority: {t['priority']}"
            for t in tasks
        ])

        prompt = f"""You are a Sr. TPM named Pooja Sonawane.
Write a brief, friendly but professional Slack message to {owner} about their project tasks.
Be specific about task names and dates. Keep it under 80 words. No fluff.

Their open tasks:
{task_lines}

Write only the message, no subject line needed."""

        message = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}]
        )
        reminder = message.content[0].text
        reminders.append(f"\n👤 REMINDER FOR: {owner}\n{'-' * 40}\n{reminder}")

    return "\n".join(reminders)

def main():
    print("\n🤖 MCP Video Product Launch — AI Agent")
    print("=" * 50)

    filepath = os.path.join(os.path.dirname(__file__), "MCP_Project_Plan.xlsx")

    print("📊 Loading project data from Smartsheet export...")
    df = load_project_data(filepath)
    print(f"   ✓ Loaded {len(df)} rows")

    print("🔍 Formatting project snapshot...")
    snapshot = format_snapshot(df)

    print("🧠 Sending to Claude for project analysis...")
    result = run_agent(snapshot)

    print("\n" + "=" * 50)
    print("📋 PROJECT ANALYSIS")
    print("=" * 50)
    print(result)

    print("\n" + "=" * 50)
    print("🔔 GENERATING OWNER REMINDERS...")
    print("=" * 50)
    owner_tasks = get_owner_tasks(df)
    print(f"   ✓ Found {len(owner_tasks)} owners with open tasks")
    reminders = generate_owner_reminders(owner_tasks)
    print(reminders)

    # Save full output
    output_path = os.path.join(os.path.dirname(__file__), "agent_output.txt")
    with open(output_path, "w") as f:
        f.write(f"Agent run: {datetime.today().strftime('%B %d, %Y %H:%M')}\n\n")
        f.write("=" * 50 + "\n")
        f.write("PROJECT ANALYSIS\n")
        f.write("=" * 50 + "\n")
        f.write(result)
        f.write("\n\n" + "=" * 50 + "\n")
        f.write("OWNER REMINDERS\n")
        f.write("=" * 50 + "\n")
        f.write(reminders)

    print(f"\n💾 Full output saved to agent_output.txt")

if __name__ == "__main__":
    main()
