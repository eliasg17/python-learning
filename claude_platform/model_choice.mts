// Import the Anthropic SDK
import Anthropic from "@anthropic-ai/sdk";

// Create the API client (reads ANTHROPIC_API_KEY from the environment)
const client = new Anthropic();

// Send the same prompt to three models to compare speed and token usage
const models = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"];
const prompt = "Define prompt caching in two sentences.";

for (const model of models) {
    // Remember the start time so we can measure how long the request takes
    const start = Date.now()
    // Top-level await works because .mts files are ES modules
    const response = await client.messages.create({
        model,  // shorthand for model: model
        max_tokens: 1024,
        messages: [{role: "user", content: prompt}],
    });
    // The response reports how many tokens went in and out (this is what you pay for)
    const { input_tokens, output_tokens } = response.usage;
    console.log(`\n[${model}] ${Date.now() - start}ms in=${input_tokens} out=${output_tokens}`);
    // Print only the text blocks of the answer
    for (const block of response.content) {
        if (block.type == "text") console.log(block.text);
    }
}
