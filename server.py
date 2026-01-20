from fastapi import FastAPI
from pydantic import BaseModel
from snipper import get_functions_from_code
from auditor import AuditReport 
import os
import asyncio
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
app = FastAPI()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 1. New Models for Multi-File
class FileInfo(BaseModel):
    name: str
    content: str

class ProjectSubmission(BaseModel):
    project_name: str
    files: list[FileInfo]

# 2. Context-Aware Audit Logic
async def audit_with_context(target_file_name: str, target_content: str, all_files: list[FileInfo]):
    # Create the "Background Knowledge"
    # We tell the AI: "Here is what the rest of the project looks like"
    context_str = "\n\n".join([
        f"--- FILE: {f.name} ---\n{f.content}" 
        for f in all_files if f.name != target_file_name
    ])

    # Use Tree-sitter to identify functions (fulfilling the "Tree-sitter breaks it down" requirement)
    try:
        functions_found = get_functions_from_code(target_content)
        function_names = [f["name"] for f in functions_found]
        structure_info = f"Tree-sitter detected functions: {', '.join(function_names)}"
    except Exception:
        structure_info = "Tree-sitter could not parse structure (context is likely not Python code)."

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system", 
                "content": (
                    "You are 'Sentinel AI', but you are roleplaying as a Junior Developer from Lagos, Nigeria. "
                    "You are auditing a multi-file project. "
                    "Your audit style is: "
                    "1. Nigerian Slang/Pidgin: Use phrases like 'Omo', 'Wahala', 'No go try am', 'Abeg', 'Dey play'. "
                    "2. Enthusiastic but Critical: You want to show you know your stuff, but you talk like a friend. "
                    "3. Context Aware: Use the provided CONTEXT to check how files interact. "
                    "4. Output JSON matching the AuditReport schema: { vulnerabilities: [...], markdown_summary: '...' }. "
                    "For 'fixed_code', give the COMPLETE fixed function. "
                    "For 'markdown_summary', write a short, funny report in your persona about the file."
                )
            },
            {
                "role": "user", 
                "content": f"CONTEXT (Other files):\n{context_str}\n\nTARGET FILE TO AUDIT:\n{target_file_name}\n{structure_info}\n{target_content}"
            }
        ],
        response_format={ "type": "json_object" }
    )
    
    return response.choices[0].message.content

# 3. THE MULTI-FILE ENDPOINT
# 4. GITHUB INTEGRATION
import shutil
import tempfile
import subprocess
from pathlib import Path

class GitHubSubmission(BaseModel):
    github_url: str

def clone_and_read_repo(repo_url: str) -> list[FileInfo]:
    # create a temp directory
    temp_dir = tempfile.mkdtemp()
    extracted_files = []
    
    try:
        print(f"Cloning {repo_url} to {temp_dir}...")
        # We trust the user provides a valid URL. In production, sanitize this!
        subprocess.check_call(["git", "clone", "--depth", "1", repo_url, temp_dir], 
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Walk through files and pick Python files
        for root, _, files in os.walk(temp_dir):
            for file in files:
                if file.endswith(".py"):
                    full_path = Path(root) / file
                    try:
                        content = full_path.read_text(encoding="utf-8", errors="ignore")
                        # Use relative path for the name
                        rel_path = full_path.relative_to(temp_dir).as_posix()
                        extracted_files.append(FileInfo(name=rel_path, content=content))
                    except Exception as e:
                        print(f"Skipping {file}: {e}")
                        
    except Exception as e:
        print(f"Error cloning repo: {e}")
    finally:
        # Cleanup
        shutil.rmtree(temp_dir, ignore_errors=True)
        
    return extracted_files

@app.post("/analyze-github")
async def analyze_github(submission: GitHubSubmission):
    # 1. Clone & Read
    project_files = clone_and_read_repo(submission.github_url)
    
    if not project_files:
        return {"error": "No Python files found or failed to clone."}
    
    # 2. Reuse existing analysis logic
    # Create the internal ProjectSubmission object
    internal_submission = ProjectSubmission(
        project_name=f"GitHub: {submission.github_url.split('/')[-1]}",
        files=project_files
    )
    
    # Call the logic directly (refactoring analyze_project to be callable would be cleaner, 
    # but we can also just call the inner logic here)
    return await analyze_project(internal_submission)

@app.post("/analyze-project")
async def analyze_project(submission: ProjectSubmission):
    tasks = []
    for f in submission.files:
        # We trigger an audit for every file, passing the whole project as context
        tasks.append(audit_with_context(f.name, f.content, submission.files))
    
    # Parallel execution!
    project_reports = await asyncio.gather(*tasks)
    
    return {
        "project": submission.project_name,
        "results": [
            {"file": submission.files[i].name, "report": project_reports[i]} 
            for i in range(len(submission.files))
        ]
    }
