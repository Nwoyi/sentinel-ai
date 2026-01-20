
import asyncio
import httpx
import json

# Define the sample project (same files as in test.py but structured for the API)
files = [
    {
        "name": "dangerous.py",
        "content": """
import os
import sqlite3

def get_user_data(username):
    # DANGER: SQL Injection
    db = sqlite3.connect("users.db")
    cursor = db.cursor()
    query = f"SELECT * FROM users WHERE username = '{username}'"
    cursor.execute(query)
    return cursor.fetchone()

def connect_to_server():
    # DANGER: Hardcoded password
    server_ip = "192.168.1.100"
    admin_password = "SuperSecretPassword123!"
    print(f"Connecting to {server_ip} with pass {admin_password}...")
    return True
"""
    },
    {
        "name": "utils.py",
        "content": """
def check_connection(ip):
    print(f"Pinging {ip}...")
    return True
"""
    }
]

payload = {
    "project_name": "Test Project Beta",
    "files": files
}

async def run_test():
    async with httpx.AsyncClient() as client:
        print("Sending project to Sentinel AI...")
        try:
            response = await client.post("http://127.0.0.1:8000/analyze-project", json=payload, timeout=60.0)
            if response.status_code == 200:
                print("\n✅ Success! Response received.")
                data = response.json()
                print(f"Project: {data['project']}\n")
                
                for result in data['results']:
                    print(f"--- Report for {result['file']} ---")
                    # Parse the INNER JSON string that comes from the LLM
                    try:
                        report_json = json.loads(result['report'])
                        print(f"Markdown Summary:\n{report_json.get('markdown_summary', 'No summary')}\n")
                        print("Vulnerabilities Found:")
                        for v in report_json.get('vulnerabilities', []):
                            print(f"- Issue: {v['issue']} ({v['severity']})")
                            print(f"  Reason: {v['reason']}")
                            print(f"  Fixed Code Snippet: {v['fixed_code'][:50]}...\n") 
                    except (json.JSONDecodeError, KeyError) as e:
                        print(f"❌ Error parsing report: {e}")
                        print(f"RAW REPORT: {result['report']}")
            else:
                print(f"❌ Error: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(run_test())
