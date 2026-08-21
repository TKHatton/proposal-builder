"""
SignalFlow - Client Automation Pipeline
Turns discovery calls into delivered automation systems
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
import shutil
import os
from pathlib import Path
from datetime import datetime
import json
import anthropic
from dotenv import load_dotenv
from welcome_packet import generate_welcome_packet

load_dotenv()

app = FastAPI(title="SignalFlow - Client Automation Pipeline")

# Setup
templates = Jinja2Templates(directory="templates")
UPLOAD_DIR = Path("uploads")
PROJECTS_DIR = Path("projects")
UPLOAD_DIR.mkdir(exist_ok=True)
PROJECTS_DIR.mkdir(exist_ok=True)

# Initialize Claude client
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


class TranscriptAnalyzer:
    """Extract requirements and structure from meeting transcripts"""
    
    def __init__(self):
        self.client = client
    
    async def analyze(self, transcript: str) -> dict:
        """Extract structured requirements from transcript"""
        
        prompt = f"""You are analyzing a client discovery call transcript to extract automation requirements.

TRANSCRIPT:
{transcript}

Extract and return a JSON object with:
1. client_name: The client's name or business name
2. business_type: What type of business
3. pain_points: List of specific problems they mentioned
4. current_tools: List of tools/systems they currently use
5. desired_automations: List of automations they want
6. priority_features: Top 3-5 features they emphasized
7. technical_requirements: Any technical constraints or requirements mentioned
8. timeline: Any timeline mentioned
9. budget_indicators: Any budget-related comments
10. next_steps: What they want to happen next

Be specific and quote relevant parts of the transcript. Focus on automation opportunities."""

        message = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        # Parse the response
        response_text = message.content[0].text
        
        # Try to extract JSON from response
        try:
            # Look for JSON in the response
            if "```json" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                json_str = response_text.split("```")[1].split("```")[0]
            else:
                json_str = response_text
            
            requirements = json.loads(json_str)
        except:
            # Fallback if JSON parsing fails
            requirements = {
                "raw_analysis": response_text,
                "client_name": "Unknown",
                "business_type": "Unknown",
                "pain_points": [],
                "current_tools": [],
                "desired_automations": [],
                "priority_features": [],
                "technical_requirements": [],
                "timeline": "Not specified",
                "budget_indicators": [],
                "next_steps": []
            }
        
        return requirements


class AutomationArchitect:
    """Design automation architecture based on requirements"""
    
    def __init__(self):
        self.client = client
    
    async def design(self, requirements: dict) -> dict:
        """Create architecture and implementation plan"""
        
        prompt = f"""You are designing an automation system for a client.

REQUIREMENTS:
{json.dumps(requirements, indent=2)}

Design a Python-based automation system. Return JSON with:
1. system_name: A clear name for the system
2. architecture: List of components/modules needed
3. tech_stack: Python libraries and tools to use
4. api_integrations: List of APIs/services to integrate
5. data_flow: How data moves through the system
6. implementation_phases: Ordered phases to build this
7. estimated_hours: Rough estimate of implementation time
8. file_structure: Proposed file/folder structure
9. key_functions: List of main functions needed
10. testing_strategy: How to test this system

Focus on Python solutions. Avoid n8n/Make/Zapier unless absolutely necessary.
Include specific Python libraries (e.g., requests, beautifulsoup4, schedule, etc.)"""

        message = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response_text = message.content[0].text
        
        try:
            if "```json" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                json_str = response_text.split("```")[1].split("```")[0]
            else:
                json_str = response_text
            
            architecture = json.loads(json_str)
        except:
            architecture = {
                "raw_design": response_text,
                "system_name": "Automation System",
                "architecture": [],
                "tech_stack": ["Python"],
                "api_integrations": [],
                "data_flow": "",
                "implementation_phases": [],
                "estimated_hours": 0,
                "file_structure": {},
                "key_functions": [],
                "testing_strategy": ""
            }
        
        return architecture


class CodeGenerator:
    """Generate Python automation code"""
    
    def __init__(self):
        self.client = client
    
    async def generate(self, architecture: dict, requirements: dict) -> dict:
        """Generate actual Python code"""
        
        prompt = f"""Generate Python code for this automation system.

ARCHITECTURE:
{json.dumps(architecture, indent=2)}

REQUIREMENTS:
{json.dumps(requirements, indent=2)}

Generate:
1. main.py - Entry point with CLI/menu
2. config.py - Configuration management
3. automations.py - Core automation functions
4. utils.py - Helper functions
5. requirements.txt - Python dependencies
6. README.md - Setup and usage instructions

For each file, provide:
- filename
- code (complete, working Python code)
- description

Make the code production-ready with:
- Error handling
- Logging
- Configuration via environment variables
- Clear function documentation
- Type hints where appropriate"""

        message = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=8000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response_text = message.content[0].text
        
        # Parse code blocks
        code_files = []
        current_file = None
        current_code = []
        
        for line in response_text.split('\n'):
            if line.startswith('```python') or line.startswith('```'):
                if current_file and current_code:
                    code_files.append({
                        'filename': current_file,
                        'code': '\n'.join(current_code)
                    })
                    current_code = []
                current_file = None
            elif 'filename:' in line.lower() or '**file:' in line.lower():
                # Extract filename
                parts = line.split(':')
                if len(parts) > 1:
                    current_file = parts[1].strip().strip('*').strip()
            elif current_file and line.strip():
                current_code.append(line)
        
        # Add last file
        if current_file and current_code:
            code_files.append({
                'filename': current_file,
                'code': '\n'.join(current_code)
            })
        
        return {
            'files': code_files,
            'total_files': len(code_files)
        }


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Main dashboard"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/upload-transcript")
async def upload_transcript(file: UploadFile = File(...)):
    """Upload and process a transcript"""
    
    # Save file
    file_path = UPLOAD_DIR / file.filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Read transcript
    transcript = file_path.read_text()
    
    # Analyze
    analyzer = TranscriptAnalyzer()
    requirements = await analyzer.analyze(transcript)
    
    # Design architecture
    architect = AutomationArchitect()
    architecture = await architect.design(requirements)
    
    # Generate code
    generator = CodeGenerator()
    code = await generator.generate(architecture, requirements)
    
    # Create project
    project_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_dir = PROJECTS_DIR / project_id
    project_dir.mkdir()
    
    # Save all data
    with open(project_dir / "requirements.json", "w") as f:
        json.dump(requirements, f, indent=2)
    
    with open(project_dir / "architecture.json", "w") as f:
        json.dump(architecture, f, indent=2)
    
    # Save generated code
    code_dir = project_dir / "code"
    code_dir.mkdir()
    
    for file_data in code['files']:
        file_path = code_dir / file_data['filename']
        with open(file_path, "w") as f:
            f.write(file_data['code'])
    
    return {
        "project_id": project_id,
        "requirements": requirements,
        "architecture": architecture,
        "code_files": code['total_files']
    }


@app.get("/api/project/{project_id}")
async def get_project(project_id: str):
    """Get project details"""
    project_dir = PROJECTS_DIR / project_id
    
    if not project_dir.exists():
        raise HTTPException(status_code=404, detail="Project not found")
    
    with open(project_dir / "requirements.json") as f:
        requirements = json.load(f)
    
    with open(project_dir / "architecture.json") as f:
        architecture = json.load(f)
    
    code_files = list((project_dir / "code").glob("*"))
    
    return {
        "project_id": project_id,
        "requirements": requirements,
        "architecture": architecture,
        "code_files": [f.name for f in code_files]
    }


@app.get("/api/project/{project_id}/download")
async def download_project(project_id: str):
    """Download complete project as zip"""
    project_dir = PROJECTS_DIR / project_id
    
    if not project_dir.exists():
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Create zip file
    import zipfile
    zip_path = Path(f"/tmp/{project_id}.zip")
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add code files
        code_dir = project_dir / "code"
        if code_dir.exists():
            for file_path in code_dir.glob("*"):
                zipf.write(file_path, f"code/{file_path.name}")
        
        # Add metadata
        for json_file in ["requirements.json", "architecture.json"]:
            json_path = project_dir / json_file
            if json_path.exists():
                zipf.write(json_path, json_file)
    
    from fastapi.responses import FileResponse
    return FileResponse(
        zip_path,
        media_type="application/zip",
        filename=f"{project_id}_automation_system.zip"
    )


@app.get("/api/project/{project_id}/welcome-packet")
async def get_welcome_packet(project_id: str):
    """Generate welcome packet HTML"""
    project_dir = PROJECTS_DIR / project_id
    
    if not project_dir.exists():
        raise HTTPException(status_code=404, detail="Project not found")
    
    with open(project_dir / "requirements.json") as f:
        requirements = json.load(f)
    
    with open(project_dir / "architecture.json") as f:
        architecture = json.load(f)
    
    project_data = {
        "requirements": requirements,
        "architecture": architecture
    }
    
    html = generate_welcome_packet(project_data)
    
    # Save to file
    packet_path = project_dir / "welcome_packet.html"
    with open(packet_path, "w") as f:
        f.write(html)
    
    from fastapi.responses import FileResponse
    return FileResponse(
        packet_path,
        media_type="text/html",
        filename=f"{project_id}_welcome_packet.html"
    )


@app.get("/api/projects")
async def list_projects():
    """List all projects"""
    projects = []
    for project_dir in PROJECTS_DIR.iterdir():
        if project_dir.is_dir():
            try:
                with open(project_dir / "requirements.json") as f:
                    req = json.load(f)
                projects.append({
                    "id": project_dir.name,
                    "client": req.get("client_name", "Unknown"),
                    "business": req.get("business_type", "Unknown"),
                    "created": project_dir.name
                })
            except:
                pass
    
    return {"projects": projects}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
