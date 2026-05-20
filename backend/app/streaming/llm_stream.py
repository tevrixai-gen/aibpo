# from openai import OpenAI
import asyncio

# client = OpenAI(api_key="sk-placeholder")

async def stream_llm(prompt: str):
    # Real implementation:
    # stream = client.chat.completions.create(
    #     model="gpt-4o",
    #     messages=[{"role": "user", "content": prompt}],
    #     stream=True
    # )
    # for chunk in stream:
    #     if chunk.choices[0].delta.content:
    #         yield chunk.choices[0].delta.content

    # Mock implementation
    tokens = ["Yes", ", I can ", "assist ", "you with that."]
    for token in tokens:
        await asyncio.sleep(0.01)
        yield token
