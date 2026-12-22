import random

import anthropic

# Create the API client (reads ANTHROPIC_API_KEY from the environment)
client = anthropic.Anthropic()

# Describe the tool to Claude: its name, what it does, and the inputs it takes
weather_tool = [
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

# The conversation so far; starts with the user's question
messages = [
    {"role": "user", "content": "Plan a road trip out of San Francisco with two stops, weighing weather and drive time."}
]

# Agent loop: keep calling Claude until it gives a final answer
while True:
    response = client.messages.create(
        model = "claude-haiku-5-5",
        max_tokens = 16000,  # large, because thinking tokens count toward this limit
        # Adaptive thinking: Claude decides when and how much to think;
        # "summarized" returns a short summary of its reasoning
        thinking = {"type": "adaptive", "display": "summarized"},
        # How much effort Claude puts into the answer
        output_config = {"effort": "high"},
        tools = weather_tool,
        messages = messages,
    )

    # Print Claude's reasoning summary and any text it wrote
    for block in response.content:
        if block.type == "thinking":
            print(f"Thinking: {block.thinking}")
        elif block.type == "text":
            print(block.text)

    print(f"Stop reason: {response.stop_reason}")
    # Anything other than a tool request means Claude is finished
    if response.stop_reason != "tool_use":
        break

    tool_results = []

    for block in response.content:
        # Only tool_use blocks have a name, input and id; skip thinking/text blocks
        if block.type == "tool_use":
            # Fake weather: a random temperature and condition, not real data
            result = f"{random.randint(55, 85)}F, {random.choice(['sunny','cloudy','foggy','rainy'])}"
            print(f"Tool call: {block.name} {block.input} -> {result}")
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,  # links the result to Claude's request
                "content": result,
            })
        
    # Add Claude's tool request and our results to the conversation, then loop
    messages.append({"role": "assistant", "content": response.content})
    messages.append({"role": "user", "content": tool_results})
