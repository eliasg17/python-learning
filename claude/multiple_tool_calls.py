from anthropic import Anthropic, beta_tool

# Create the API client (reads ANTHROPIC_API_KEY from the environment)
client = Anthropic()

# @beta_tool turns a normal function into a tool Claude can call.
# It builds the tool definition (name, description, input schema) from the
# function name, type hints and docstring, so we don't write the JSON by hand.
@beta_tool
def get_weather(city: str) -> str:
    """Get today's current weather for a city.

    Args:
        city: The city to check
    """
    print("Tool call: get_weather", {"city": city})
    # Hardcoded answer, not real weather
    return f"{city} today: 34F, snow flurries"

@beta_tool
def get_forecast(city: str) -> str:
    """Get the weather forecast for the next few days for a city.

    Args:
        city: The city to check
    """
    print("Tool call: get_forecast", {"city": city})
    # Hardcoded answer, not a real forecast
    return f"{city} next three days: 38F, 45F, and 52F, sunny"

# The tool runner replaces the manual while-loop from agent.py: it calls Claude,
# runs any requested tools, sends the results back, and repeats automatically.
runner = client.beta.messages.tool_runner(
    model = "claude-sonnet-5-5",
    max_tokens=1024,
    messages=[
        {
            "role": "user",
            # This question needs both tools, so Claude calls them both
            "content": "I'm packing for a three-day trip to Malaga. What's the weather today and over the next few days?",
        }
    ],
    tools=[get_weather, get_forecast]
)

# Run the loop until Claude gives its final answer, then print the text
final_message = runner.until_done()
for block in final_message.content:
    if block.type == "text":
        print(block.text)
