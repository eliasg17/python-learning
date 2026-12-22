import json
import urllib.error
import urllib.parse
import urllib.request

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

# Open-Meteo reports conditions as numeric codes; this translates them to words
WEATHER_CODES = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 48: "freezing fog",
    51: "light drizzle", 53: "drizzle", 55: "heavy drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain",
    71: "light snow", 73: "snow", 75: "heavy snow",
    80: "light showers", 81: "showers", 82: "heavy showers",
    95: "thunderstorm", 96: "thunderstorm with hail", 99: "severe thunderstorm with hail",
}

# Small helper: call a URL with query parameters and return the parsed JSON
def fetch_json(url, params):
    full_url = f"{url}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(full_url, timeout=10) as resp:
        return json.load(resp)

# Look up real, current weather for a city using the free Open-Meteo API
def get_weather(city):
    # Step 1: turn the city name into coordinates
    geo = fetch_json(
        "https://geocoding-api.open-meteo.com/v1/search",
        {"name": city, "count": 1},
    )
    if not geo.get("results"):
        return f"Could not find a location called '{city}'."
    place = geo["results"][0]

    # Step 2: get the current weather at those coordinates
    data = fetch_json(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,apparent_temperature,weather_code,wind_speed_10m,precipitation",
        },
    )["current"]

    # Step 3: format a readable summary for Claude
    condition = WEATHER_CODES.get(data["weather_code"], "unknown conditions")
    return (
        f"Weather in {place['name']}, {place.get('country', '')}: {condition}, "
        f"{data['temperature_2m']}°C (feels like {data['apparent_temperature']}°C), "
        f"wind {data['wind_speed_10m']} km/h, precipitation {data['precipitation']} mm"
    )

# The code that runs when Claude asks to use a tool
def run_tool(name, tool_input):
    if name == "get_weather":
        try:
            return get_weather(tool_input["city"])
        except (urllib.error.URLError, TimeoutError) as e:
            # Return the error as text so Claude can explain it instead of crashing
            return f"Weather lookup failed: {e}"
    raise ValueError(f"Unknown tool: {name}")

# Ask the user for a city instead of hardcoding one
city = input("Which city are you in? ").strip()

# The conversation so far; starts with the user's question
messages = [
    {"role": "user", "content": f"What should I wear in {city} today?"}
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
