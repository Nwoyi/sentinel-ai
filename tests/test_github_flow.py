
import asyncio
import httpx
import json

REPO_URL = "https://github.com/kennethreitz/samplemod"

async def run_test():
    async with httpx.AsyncClient() as client:
        print(f"Sending GitHub Repo {REPO_URL} to Sentinel AI...")
        try:
            # Increase timeout because cloning + analyzing takes time
            response = await client.post("http://127.0.0.1:8000/analyze-github", 
                                       json={"github_url": REPO_URL}, 
                                       timeout=120.0)
            
            if response.status_code == 200:
                print("\n✅ Success! Analysis Received.")
                data = response.json()
                print(f"Project: {data.get('project')}")
                
                results = data.get('results', [])
                print(f"Analyzed {len(results)} files.\n")
                
                # Show just the first 2 reports to avoid spamming terminal
                for result in results[:2]:
                    print(f"--- Report for {result['file']} ---")
                    try:
                        report_json = json.loads(result['report'])
                        print(f"Markdown Summary:\n{report_json.get('markdown_summary', 'No summary')}\n")
                        vulnerabilities = report_json.get('vulnerabilities', [])
                        if vulnerabilities:
                            print(f"Found {len(vulnerabilities)} vulnerabilities.")
                        else:
                            print("No major vulnerabilities found (clean code!).")
                    except Exception as e:
                         print(f"Raw Report: {result['report'][:100]}...")
            else:
                print(f"❌ Error: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(run_test())
