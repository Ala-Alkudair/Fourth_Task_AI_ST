
import os
import cohere
from dotenv import load_dotenv

load_dotenv()

co = cohere.ClientV2(
    api_key=os.environ["COHERE_API_KEY"]
)

response = co.chat(
    model="command-a-03-2025",
    messages=[
        {
            "role": "user",
            "content": "Hello"
        }
    ]
)

print(response.message.content[0].text)


