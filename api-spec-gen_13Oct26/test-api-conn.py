import os
from openai import AzureOpenAI

print("Endpoint:", os.environ.get("AZURE_OPENAI_ENDPOINT"))
print("Deployment:", os.environ.get("AZURE_OPENAI_DEPLOYMENT"))
print("API Version:", os.environ.get("AZURE_OPENAI_API_VERSION"))

client = AzureOpenAI(
    api_key=os.environ['AZURE_OPENAI_API_KEY'],
    azure_endpoint=os.environ['AZURE_OPENAI_ENDPOINT'],
    api_version=os.environ.get('AZURE_OPENAI_API_VERSION', '2023-12-01-preview')
)

try:
    response = client.chat.completions.create(
        model=os.environ['AZURE_OPENAI_DEPLOYMENT'],
        messages=[{"role": "user", "content": "Hello"}]
    )
    print(response)
except Exception as e:
    print("Error:", e)
    

#export AZURE_OPENAI_ENDPOINT=https://aoai-apispec-r1.openai.azure.com
#export AZURE_OPENAI_API_KEY=8LqqDVA10dsmi9Q31PaEhKbHTiMCABlSsV3E2Jt8Md7I0FsYP22EJQQJ99BIAC5RqLJXJ3w3AAABACOG2fW1
#export AZURE_OPENAI_DEPLOYMENT='gpt-4.1-apim'
#export AZURE_OPENAI_API_VERSION="2025-04-14"