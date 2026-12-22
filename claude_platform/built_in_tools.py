import anthropic

# Create the API client (reads ANTHROPIC_API_KEY from the environment)
client = anthropic.Anthropic()

# Built-in "server tools" run on Anthropic's servers, so we don't write any
# tool code or a tool loop: we just enable the tool and Claude uses it.

# Example 1: web search. Claude searches the web and answers from the results.
search_response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1024,
    # Built-in tools are enabled by type (the version is part of the name) and name
    tools=[{"type":"web_search_20260209", "name":"web_search"}],
    messages=[{
        "role":"user",
        "content":"What is Anthropic's latest model release?"
    }],
)

# The response mixes block types: print the searches Claude ran and its answer
for block in search_response.content:
    if block.type == "server_tool_use":
        # Claude's search request (what it searched for)
        print(f"Tool call: {block.name} - {block.input}")
    elif block.type == "text":
        print(block.text)

# Example 2: code execution. Claude writes and runs code in a sandbox.
search_response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1024,
    tools=[{"type":"code_execution_20260120", "name":"code_execution"}],
    messages=[{
        "role":"user",
        "content":"Calculate the mean and the standard deviation of [1,2,3,4,5,6,7,8,9,10]"
    }],
)

for block in search_response.content:
    if block.type == "server_tool_use":
        # The code Claude decided to run
        print(f"Tool call: {block.name} - {block.input}")
    elif block.type == "bash_code_execution_tool_result":
        # What the code printed when it ran in the sandbox
        print(f"stdout: {block.content.stdout}")
    elif block.type == "text":
        print(block.text)
