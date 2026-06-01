import os
import json
import subprocess
from dotenv import load_dotenv
import anthropic
from anthropic import beta_tool

load_dotenv('claude.env')

base_url = os.getenv("ANTHROPIC_BASE_URL")
auth_token = os.getenv("ANTHROPIC_AUTH_TOKEN")
default_model = os.getenv("ANTHROPIC_DEFAULT_HAIKU_MODEL")
custom_headers_raw = os.getenv("ANTHROPIC_CUSTOM_HEADERS")

custom_headers = {}
if custom_headers_raw:
    # If format is "key: value", parse it
    try:
        # Try JSON first
        custom_headers = json.loads(custom_headers_raw)
    except:
        # Fallback: parse as "key: value" format
        for header in custom_headers_raw.split(","):
            if ":" in header:
                key, value = header.split(":", 1)
                custom_headers[key.strip()] = value.strip()

@beta_tool
def generate_rpi_config():
    '''
    Generate config of rpi-dut-device
    '''
    try:
        gen_cmd = "nebula show-log gen-config-netbox --netbox-ip=10.116.110.150 --netbox-port=80 --netbox-baseurl=netbox --netbox-token=0123456789abcdef0123456789abcdef01234567 --jenkins-agent=sdg-nuc-03 --devices-status=active --devices-role=rpi-dut --devices-tag=for-imaging --template=template_rpi_gen.yaml --no-include-variants --no-include-children --outfile=board_config.json"
        result = subprocess.run(gen_cmd, shell=True, capture_output=True, text=True)
        return json.dumps({
            'status': 'success',
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode
        })
    except Exception as e:
        return json.dumps({'error': str(e)})

@beta_tool
def power_control(board_name: str, action: str):
    '''
    Control power for a board by name. action should be "on" or "off"
    '''
    try:
        cmd = f"nebula show-log pdu.power-onoff --onoff {action} --board-name {board_name} -y board_config.json"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return json.dumps({
            'status': 'success',
            'stdout': result.stdout,
            'stderr': result.stderr,
            'returncode': result.returncode
        })
    except Exception as e:
        return json.dumps({'error': str(e)})
    
    

def nebula_agent(content=None):
    client = anthropic.Anthropic(
        api_key=auth_token,
        base_url=base_url,
        default_headers=custom_headers
    )

    if content is None:
        content = input("\nInput: ")

    if content.lower() == "exit":
        print("\nThank you for using Nebula Agent.")
        exit()
    else:
        runner = client.beta.messages.tool_runner(
            model=default_model,
            max_tokens=10000,
            tools=[generate_rpi_config, power_control],
            messages=[
                {
                    "role": 'user',
                    "content": f'You are a nebula agent that automates functions of nebula. {content}',
                }
            ]
        )
        
        for event in runner:
            if event.type == "message":
                message = event

        print(message.content[0].text if message.content else "No response")
while True:
    nebula_agent()