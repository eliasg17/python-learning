import anthropic

# Create the API client (reads ANTHROPIC_API_KEY from the environment)
client = anthropic.Anthropic()

# Managed Agents: Anthropic hosts the agent loop and a sandbox for you, so there's
# no while-loop or tool code to write. You set up three things, then chat with it.

# 1. The agent: its model, instructions and tools (this is the reusable "blueprint")
agent = client.beta.agents.create(
    name="Line Counter",
    model="claude-sonnet-5-5",
    system="You are a helpful agent that completes small file tasks.",
    # Enable the built-in toolset (file access, shell, etc.) with default settings
    tools=[{
        "type": "agent_toolset_20260401", "default_config": {"enabled": True}
    }],
)

# 2. The environment: the cloud sandbox where the agent's tools actually run
environment = client.beta.environments.create(
    name="line-counter-env",
    config={
        "type": "cloud",
        "networking": {"type": "limited"},  # restricted internet access
    },
)

# 3. The session: one conversation that connects the agent to the environment
session = client.beta.sessions.create(
    agent=agent.id,
    environment_id=environment.id,
    title="Count lines demo",
)

# Open the event stream first, so no events are missed after we send the message
with client.beta.sessions.events.stream(session_id=session.id) as stream:
    # Send the user's task to the agent as an event
    client.beta.sessions.events.send(
        session_id=session.id,
        events=[{
            "type": "user.message",
            "content": [{
                "type": "text",
                "text": "Create a file in the temp directory, count its line, and report back.",
            }],
        }],
    )
    # Read events as the agent works, until it goes idle
    for event in stream:
        if event.type == "agent.message":
            # The agent's text, printed as it arrives
            for block in event.content:
                if block.type == "text":
                    print(block.text, end="", flush=True)
        elif event.type == "agent.tool_use":
            # The agent used a tool (e.g. wrote a file or ran a command)
            print(f"\n[tool] {event.name}")
        elif event.type == "session.status_idle":
            # No more work to do: the agent has finished the task
            print("\n--- Agent done ---")
            break
