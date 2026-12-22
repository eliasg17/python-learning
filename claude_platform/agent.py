import anthropic

# Create the API client (reads ANTHROPIC_API_KEY from the environment)
client = anthropic.Anthropic()

# Describe the tool to Claude: its name, what it does, and the inputs it takes
tools = [
    {
        "name": "get_weather",
        "description": "Get current weather for a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "The city to get weather for",
                }
            },
            "required": ["city"],
        },
    }
]

# The code that actually runs when Claude asks to use a tool
def run_tool(name, tool_input):
    if name == "get_weather":
        # Hardcoded answer, not real weather
        return f"Weather in {tool_input['city']}: 95F sunny"
    raise ValueError(f"Unknown tool: {name}")

# The conversation so far; starts with the user's question
messages = [
    {"role": "user", "content": "What should I wear in Austin today?"}
]

# Agent loop: keep calling Claude until it gives a final answer
while True:
    response = client.messages.create(
        model = "claude-sonnet-5-5",
        max_tokens = 1024,
        tools = tools,
        messages = messages,
    )

    print(f"Stop reason: {response.stop_reason}")

    # Claude is done: print its text answer and exit the loop
    if response.stop_reason == "end_turn":
        for block in response.content:
            if block.type == "text":
                print(block.text)
        break

    # Claude wants to use a tool: run it and send the result back
    elif response.stop_reason == "tool_use":
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                result = run_tool(block.name, block.input)
                print(f"Tool call: {block.name} {block.input} -> {result}")
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,  # links the result to Claude's request
                        "content": result,
                    }
                )
        # Add Claude's tool request and our results to the conversation, then loop
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": tool_results})

    # Anything else (e.g. hit max_tokens): stop
    else:
        print(f"Stopped early: {response.stop_reason}")
        break
