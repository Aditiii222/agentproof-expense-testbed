import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

model = os.environ.get("GEMINI_MODEL")
if not model:
    print("Available flash models:")
    for m in client.models.list():
        if "flash" in m.name.lower():
            print(" ", m.name)
    print("\nPick one, add GEMINI_MODEL=<name> to .env, and run again.")
else:
    reply = client.models.generate_content(model=model, contents="Say hello in one word.")
    print(reply.text)