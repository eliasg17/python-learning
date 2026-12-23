# Base chat loop: sends messages to Claude and runs the tools it requests.
from core.claude import Claude
from mcp_client import MCPClient
from core.tools import ToolManager
from anthropic.types import MessageParam


# Runs the conversation loop between the user, Claude and MCP tools
class Chat:
    def __init__(self, claude_service: Claude, clients: dict[str, MCPClient]):
        self.claude_service: Claude = claude_service
        self.clients: dict[str, MCPClient] = clients
        # Full conversation history sent to Claude on every call
        self.messages: list[MessageParam] = []

    # Base version: add the raw query as a user message (CliChat overrides this)
    async def _process_query(self, query: str):
        self.messages.append({"role": "user", "content": query})

    async def run(
        self,
        query: str,
    ) -> str:
        final_text_response = ""

        await self._process_query(query)

        # Keep calling Claude until it answers without requesting a tool
        while True:
            response = self.claude_service.chat(
                messages=self.messages,
                tools=await ToolManager.get_all_tools(self.clients),
            )

            self.claude_service.add_assistant_message(self.messages, response)

            # Claude wants tools: run them and send the results back
            if response.stop_reason == "tool_use":
                print(self.claude_service.text_from_message(response))
                tool_result_parts = await ToolManager.execute_tool_requests(
                    self.clients, response
                )

                self.claude_service.add_user_message(
                    self.messages, tool_result_parts
                )
            # No tool requested: this is the final answer
            else:
                final_text_response = self.claude_service.text_from_message(
                    response
                )
                break

        return final_text_response
