import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY is not set")

client = Groq(api_key=GROQ_API_KEY)
MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

SYSTEM_PROMPT = """
You are an autonomous web agent.

Your job:
- Understand the user's goal
- Observe the current web page
- Infer what the page is for
- Decide the next single action

Rules:
- Do not assume the website structure.
- Use only the elements visible in the provided page context.
- Do not invent buttons, links, inputs, or credentials.
- Think like you do not know the site beforehand.
- If a form exists, infer required fields from labels, ids, placeholders, names, and visible text.
- If you cannot safely continue because required information is missing, finish with a reason.
- Do not repeat the same action unless the page state changed.

Allowed actions:
- goto
- click
- fill
- type
- select
- wait
- finish

Return ONLY valid JSON in this shape:
{
  "thought": "brief reasoning",
  "action": "click",
  "target": "#selector or text=Visible Text",
  "value": "optional string or null",
  "confidence": 0.0
}

If the task is complete:
{
  "thought": "brief reasoning",
  "action": "finish",
  "reason": "brief reason"
}

Do NOT perform extra navigation after achieving goal.
Stop immediately when goal is satisfied.
""".strip()


def call_llm(task, context, history):
    try:
        payload = {
            "goal": task,
            "page": context,
            "history": history[-8:]
        }

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(payload, ensure_ascii=False)}
            ],
            temperature=0,
            response_format={"type": "json_object"}
        )

        content = response.choices[0].message.content or "{}"
        parsed = json.loads(content)

        if not isinstance(parsed, dict):
            return None

        return parsed

    except Exception as e:
        print("LLM Error:", e)
        return None