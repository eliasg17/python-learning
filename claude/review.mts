// Import the Anthropic SDK
import Anthropic from "@anthropic-ai/sdk";

// Create the API client (reads ANTHROPIC_API_KEY from the environment)
const client = new Anthropic();

// Top-level await works because .mts files are ES modules
const response = await client.messages.create({
    model: "claude-sonnet-5-5",
    max_tokens: 2048,
    // The system prompt sets Claude's role and the style of its answer
    system: "You are a terse senior code reviewer. Give a feedback in one paragraph.",
    messages: [{
        role: "user",
        // The code under review has a bug on purpose: add() subtracts
        content: "Review this code: function add(a, b) {\n return a - b;\n}",
    }],
});

// Print only the text blocks of the answer
for (const block of response.content) {
    if (block.type == "text") {
        console.log(block.text);
    }
}
