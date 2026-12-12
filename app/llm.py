"""
Turns the retrieved catalog text into a friendly answer.

- With OPENAI_API_KEY set: asks the model to answer ONLY from the catalog text.
- Without a key: "demo mode" just shows the catalog text, so the project runs for free.
"""
import os

SYSTEM_PROMPT = (
    "You are the BrewBuddy shopping assistant. Answer the customer's question using ONLY "
    "the catalog information provided. If the answer is not in it, say you don't know and "
    "suggest contacting support. Keep answers short and friendly."
)


def generate_answer(question, catalog_passages):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        bullet_list = "\n".join(f"- {passage}" for passage in catalog_passages)
        return "(Demo mode, no AI key set) Here is what our catalog says:\n" + bullet_list

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        catalog_text = "\n".join(f"- {passage}" for passage in catalog_passages)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0.2,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Catalog:\n{catalog_text}\n\nQuestion: {question}"},
            ],
        )
        return response.choices[0].message.content
    except Exception as error:  # network problem, bad key, etc.
        print("LLM error:", error)
        return "Sorry, the AI service is unavailable right now. Please try again in a moment."
