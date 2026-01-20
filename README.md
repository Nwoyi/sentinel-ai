# Sentinel AI 🛡️

> **Production-Grade Code Reviewer** with a Nigerian Junior Dev Persona

Sentinel AI is a FastAPI-powered code analysis tool that audits Python projects for bugs, security vulnerabilities, and style issues. It uses Tree-sitter for code parsing and OpenAI's GPT-4 for intelligent analysis.

## Features

- 🔍 **Multi-File Context Analysis**: Understands how functions interact across files
- 🌍 **GitHub Integration**: Analyze any public repository by URL
- 🎭 **Unique Persona**: Reviews written in Nigerian Pidgin English ("Omo, this code get wahala!")
- 🔒 **Security Focused**: Detects SQL injection, hardcoded secrets, command injection
- 📝 **Markdown Reports**: Get detailed, readable audit reports
- 🔧 **Auto-Fix Suggestions**: Provides corrected code for every issue

## Quick Start

### Local Development

```bash
# Clone the repo
git clone https://github.com/Nwoyi/sentinel-ai.git
cd sentinel-ai

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Add your OPENAI_API_KEY to .env

# Run the server
uvicorn server:app --reload
```

### API Endpoints

#### 1. Analyze Local Files
```bash
POST /analyze-project
{
  "project_name": "My Project",
  "files": [
    {"name": "main.py", "content": "..."}
  ]
}
```

#### 2. Analyze GitHub Repository
```bash
POST /analyze-github
{
  "github_url": "https://github.com/user/repo"
}
```

## Example Response

```json
{
  "project": "GitHub: samplemod",
  "results": [
    {
      "file": "app.py",
      "report": {
        "markdown_summary": "Omo! This code dey expose password. No go try am for production!",
        "vulnerabilities": [
          {
            "issue": "Hardcoded Secret",
            "severity": "High",
            "reason": "Password dey inside the code. Hacker go chop us raw!",
            "fixed_code": "..."
          }
        ]
      }
    }
  ]
}
```

## Deployment

### Render.com (Recommended)

1. Push to GitHub
2. Connect your repo to Render
3. Add `OPENAI_API_KEY` environment variable
4. Deploy! 🚀

The `render.yaml` is already configured.

## Tech Stack

- **FastAPI**: Modern Python web framework
- **Tree-sitter**: Code parsing and AST analysis
- **OpenAI GPT-4**: Intelligent vulnerability detection
- **Uvicorn**: ASGI server

## Project Structure

```
sentinel-ai/
├── server.py           # Main FastAPI application
├── auditor.py          # Pydantic models for audit reports
├── snipper.py          # Tree-sitter code parsing
├── requirements.txt    # Python dependencies
├── render.yaml         # Render deployment config
└── tests/
    ├── verify_sentinel.py      # Local file test
    └── test_github_flow.py     # GitHub integration test
```

## License

MIT

---

**Built with ❤️ and plenty of "Wahala" by a Junior Dev**
