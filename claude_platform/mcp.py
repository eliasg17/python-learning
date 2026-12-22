import os
import anthropic
from dotenv import load_dotenv

# Load variables (e.g. LINEAR_MCP_TOKEN) from the .env file into the environment
load_dotenv()
client = anthropic.Anthropic()

# MCP (Model Context Protocol) lets Claude use tools hosted on a remote server.
# Here the server is Linear's, and Anthropic's API connects to it for us.
# MCP support is in beta, so we call client.beta.messages and pass the beta flag.
response = client.beta.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1024,
    messages=[{
        "role":"user",
        "content":"What tools do you have available?"
    }],
    # Which MCP server to connect to
    mcp_servers=[{
        "type":"url",
        "url":"https://mcp.linear.app/mcp",
        "name":"linear",  # the label used to refer to this server below
        "authorization_token": os.environ["LINEAR_MCP_TOKEN"],  # keeps the secret out of the code
    }],
    # Choose which of the server's tools Claude may use
    tools=[{
        "type": "mcp_toolset",
        "mcp_server_name": "linear",  # must match the name above
        "default_config": {
            "enabled": False  # start with every tool switched off...
        },
        "configs": {
            # ...then allow only these two read-only tools
            "list_issues": {"enabled": True},
            "get_issue": {"enabled": True},
        },
    }],
    betas=["mcp-client-2025-11-20"],
)

# Print the whole response object (not just the text)
print(response)
