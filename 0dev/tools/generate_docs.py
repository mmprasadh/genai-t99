# generate_docs.py
import os
from openai import AzureOpenAI

client = AzureOpenAI(
    api_key=os.environ['AZURE_OPENAI_API_KEY'],
    azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT'],
    api_version=os.getenv('AZURE_OPENAI_API_VERSION', '2024-10-21')
)

# Load the fixed spec
with open('eam-api-fixed.yaml', 'r') as f:
    spec_content = f.read()

# Generate documentation
response = client.chat.completions.create(
    model=os.environ['AZURE_OPENAI_DEPLOYMENT'],
    messages=[
        {
            "role": "system",
            "content": "You are a technical writer creating API documentation."
        },
        {
            "role": "user",
            "content": f"""Generate comprehensive API documentation in Markdown format for this OpenAPI spec:

{spec_content}

Include:
- Overview and purpose
- Authentication details
- Endpoint descriptions with examples
- Request/response schemas
- Error handling
- Code examples

Make it developer-friendly and easy to understand."""
        }
    ],
    temperature=0.3,
    max_tokens=6000
)

docs_md = response.choices[0].message.content

with open('banking-api-docs.md', 'w') as f:
    f.write(docs_md)

print("✅ Documentation generated: banking-api-docs.md")