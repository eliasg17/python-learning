# Thin wrapper around the Anthropic API client.
from anthropic import Anthropic
from anthropic.types import Message


# Small wrapper around the Anthropic messages API
class Claude:
    def __init__(self, model: str):
        self.client = Anthropic()
        self.model = model

    # Append a user turn (accepts a Message or plain content such as tool results)
    def add_user_message(self, messages: list, message):
        user_message = {
            "role": "user",
            "content": message.content
            if isinstance(message, Message)
            else message,
        }
        messages.append(user_message)

    # Append an assistant turn to the history
    def add_assistant_message(self, messages: list, message):
        assistant_message = {
            "role": "assistant",
            "content": message.content
            if isinstance(message, Message)
            else message,
        }
        messages.append(assistant_message)

    # Join all text blocks of a response, skipping tool_use blocks
    def text_from_message(self, message: Message):
        return "\n".join(
            [block.text for block in message.content if block.type == "text"]
        )

    # Send the history to Claude; thinking, tools and system prompt are optional
    def chat(
        self,
        messages,
        system=None,
        temperature=1.0,
        stop_sequences=[],
        tools=None,
        thinking=False,
        thinking_budget=1024,
    ) -> Message:
        params = {
            "model": self.model,
            "max_tokens": 8000,
            "messages": messages,
            "temperature": temperature,
            "stop_sequences": stop_sequences,
        }

        # Extended thinking: Claude reasons first, up to thinking_budget tokens
        if thinking:
            params["thinking"] = {
                "type": "enabled",
                "budget_tokens": thinking_budget,
            }

        if tools:
            params["tools"] = tools

        if system:
            params["system"] = system

        message = self.client.messages.create(**params)
        return message
