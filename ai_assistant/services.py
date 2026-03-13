import os
from google import genai


class GeminiService:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is not configured.")
        self.client = genai.Client(api_key=api_key)

    def generate_answer(self, model_name, system_prompt, context, question):
        prompt = f"""
System Instructions:
{system_prompt}

Course Context:
{context}

Student Question:
{question}

Answer only from the provided course context.
If the answer is not available in the context, say:
"I couldn't find that in this course material. Please ask your trainer."
"""

        response = self.client.models.generate_content(
            model=model_name,
            contents=prompt,
        )

        return response.text if hasattr(response, "text") else "No response generated."