import os
import subprocess
import sys

ENV_FILE = 'claude.env'

def install_packages():
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'anthropic', 'python-dotenv'])

try:
    from anthropic import Anthropic
    from dotenv import load_dotenv
except ImportError:
    print('Installing required packages...')
    install_packages()
    from anthropic import Anthropic
    from dotenv import load_dotenv
else:
    print('Packages are already installed')

def ensure_env_file():
    if os.path.exists(ENV_FILE):
        return
    try:
        portkey = input('Input your portkey: ')
        with open(ENV_FILE, 'w') as file:
            file.write(f'''ANTHROPIC_BASE_URL=https://api.portkey.ai
ANTHROPIC_AUTH_TOKEN=portkey
ANTHROPIC_DEFAULT_HAIKU_MODEL=@bedrock-global/us.anthropic.claude-haiku-4-5-20251001-v1:0
ANTHROPIC_CUSTOM_HEADERS=x-portkey-api-key: {portkey}''')
        print(f'Created {ENV_FILE}')
    except OSError as e:
        print(f'Error creating {ENV_FILE}: {e}')

ensure_env_file()
load_dotenv(ENV_FILE)

model = os.getenv("ANTHROPIC_DEFAULT_HAIKU_MODEL")
api_key = os.getenv("ANTHROPIC_API_KEY")

client = Anthropic(api_key=api_key)


prompt = input("Enter your prompt: ")

response = client.messages.create(
    model=model,
    max_tokens=3200,
    thinking={'type': 'enabled', 'budget_tokens': 1600},
    messages=[
        {
            'role': 'user',
            'content': prompt,
        }
    ]
)

for block in response.content:
    if block.type == "thinking":
        print(f"Thinking: {block.thinking}")
    elif block.type == "text":
        print(f"Text: {block.text}\n")
        print(f'Input tokens: {response.usage.input_tokens}')
        print(f'Output tokens: {response.usage.output_tokens}')