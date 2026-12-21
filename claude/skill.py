import anthropic
#from anthropic.lib import files_from_dir
import os
from dotenv import load_dotenv

# Load variables from the .env file (SKILL_ID, ANTHROPIC_API_KEY) into the environment
load_dotenv()
SKILL_ID = os.environ["SKILL_ID"]  # fails with a clear KeyError if it's missing
client = anthropic.Anthropic()

# One-time setup (already done): upload the local skill folder to your account.
# Running it prints the skill id that is stored as SKILL_ID in .env.
#skill = client.skills.create(
#    display_name="Status Report Generator",
#    files=files_from_dir("claude/status-report-skill"),
#)
#print(skill.id)

# Hardcoded example input: the raw activity log the skill will turn into a report
activity_log = """
09:05 - Reviewed and merged PR #142 (fix login redirect bug)
10:30 - Team standup; agreed to move the API rate-limit work to next sprint
11:15 - Investigated slow dashboard queries; added an index on orders.created_at (load time 4.2s -> 0.8s)
14:00 - Wrote unit tests for the payment webhook handler (12 tests, all passing)
16:20 - Started the draft of the v2.3 release notes; still waiting on QA sign-off for the export feature
"""

response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=2048,
    # Attach the custom skill (a packaged set of instructions/files) to the request
    container={
        "skills": [{
            "type": "custom",
            "skill_id": SKILL_ID,
            "version": "latest",  # always use the newest version of the skill
        }]
    },
    # Skills run inside the code execution sandbox, so this tool must be enabled
    tools=[{
        "type": "code_execution_20260120",
        "name": "code_execution",
    }],
    messages=[{
        "role": "user",
        "content": f"Generate the daily status report from this activity log:\n\n{activity_log}"
    }],
)

# Print the report text
for block in response.content:
    if block.type == "text":
        print(block.text)

print(f"Stop reason: {response.stop_reason}")
