"""
SignalFlow - Client Automation Pipeline
Turns discovery calls into delivered automation systems
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
import re
import shutil
import os
from pathlib import Path
from datetime import datetime
import json
import yaml
import anthropic
from dotenv import load_dotenv
from welcome_packet import generate_welcome_packet

load_dotenv()

app = FastAPI(title="SignalFlow - Client Automation Pipeline")

# Setup
templates = Jinja2Templates(directory="templates")
UPLOAD_DIR = Path("uploads")
PROJECTS_DIR = Path("projects")
MEMORY_DIR = Path("memory")
# Memory lives as plain markdown notes so the whole folder can be opened
# directly as an Obsidian vault - one note per client project.
VAULT_DIR = MEMORY_DIR / "vault"
UPLOAD_DIR.mkdir(exist_ok=True)
PROJECTS_DIR.mkdir(exist_ok=True)
VAULT_DIR.mkdir(parents=True, exist_ok=True)

# Initialize Claude client
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def _truncate(text: str, length: int = 80) -> str:
    text = str(text)
    return text if len(text) <= length else text[:length].rstrip() + "..."


def _slugify(text: str) -> str:
    slug = re.sub(r'[^a-zA-Z0-9]+', '-', text or '').strip('-').lower()
    return slug or 'unknown'


def _read_frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    try:
        data = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError:
        data = {}
    return data, parts[2]


def write_memory_note(entry: dict) -> Path:
    """Save this project as an Obsidian-readable markdown note in the vault."""
    client_slug = _slugify(entry.get("client_name", "unknown"))
    business_slug = _slugify(entry.get("business_type", "unknown"))
    note_path = VAULT_DIR / f"{entry['project_id']}_{client_slug}.md"

    pain_points = entry.get("pain_points") or []
    opportunity_names = entry.get("opportunity_names") or []

    frontmatter = {
        "project_id": entry["project_id"],
        "client": entry.get("client_name", "Unknown"),
        "business_type": entry.get("business_type", "Unknown"),
        "date": (entry.get("timestamp") or datetime.now().isoformat())[:10],
        "tags": ["client-project", business_slug],
        "pain_points": pain_points,
        "opportunities_suggested": opportunity_names,
    }

    body_lines = [
        f"# {entry.get('client_name', 'Unknown')}",
        "",
        f"**Business type:** {entry.get('business_type', 'Unknown')}",
        "",
        "## Pain Points",
    ]
    body_lines += [f"- {p}" for p in pain_points] or ["- None noted"]
    body_lines += ["", "## Opportunities Suggested"]
    body_lines += [f"- {name}" for name in opportunity_names] or ["- None noted"]
    body_lines.append("")

    note_text = "---\n" + yaml.safe_dump(frontmatter, sort_keys=False).strip() + "\n---\n\n" + "\n".join(body_lines)
    note_path.write_text(note_text, encoding="utf-8")
    return note_path


def load_memory_digest(limit: int = 15) -> str:
    """Summarize recent past projects (from the Obsidian vault) so new
    suggestions can draw on what has come up for similar clients before."""
    notes = sorted(VAULT_DIR.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)[:limit]
    if not notes:
        return "No past projects yet."

    digest_lines = []
    for note_path in notes:
        frontmatter, _ = _read_frontmatter(note_path)
        pain_points = frontmatter.get("pain_points") or []
        opportunities = frontmatter.get("opportunities_suggested") or []
        digest_lines.append(
            f"- {frontmatter.get('business_type', 'Unknown business')}: "
            f"pain points = {', '.join(pain_points[:3]) or 'none noted'}; "
            f"previously suggested = {', '.join(opportunities[:5]) or 'none noted'}"
        )
    return "\n".join(digest_lines)


def extract_opportunity_names(opportunities: dict) -> list:
    names = []
    for key in ("additional_agents", "additional_systems", "ai_assistants", "other_opportunities"):
        for item in opportunities.get(key, []) or []:
            if isinstance(item, dict) and item.get("name"):
                names.append(item["name"])
    return names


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
            model="claude-sonnet-5",
            thinking={"type": "disabled"},
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        # Parse the response
        response_text = next((block.text for block in message.content if block.type == "text"), "")
        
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
            model="claude-sonnet-5",
            thinking={"type": "disabled"},
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response_text = next((block.text for block in message.content if block.type == "text"), "")
        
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
            model="claude-sonnet-5",
            thinking={"type": "disabled"},
            max_tokens=20000,
            messages=[{"role": "user", "content": prompt}]
        )

        response_text = next((block.text for block in message.content if block.type == "text"), "")

        # Parse code blocks. The model's format varies between requests
        # (numbered heading, bold header, "filename:" label, etc.), and
        # files like README.md often contain their own nested example
        # fences. So split the response into per-file sections using the
        # filename headers first, then take the first fenced block within
        # each section - this keeps a nested fence in one file's section
        # from bleeding into another file's content.
        ext = r'py|txt|md|json|yaml|yml|cfg|ini|env|toml'
        header_pattern = re.compile(
            r'^\s{0,3}(?:#{1,4}\s*)?(?:\d+\.\s*)?\**'
            r'(?:[Ff]ile(?:name)?\s*:?\s*)?\**`?([\w\-]+\.(?:' + ext + r'))`?\**\s*$',
            re.MULTILINE
        )
        fence_pattern = re.compile(r'```[a-zA-Z]*\n(.*?)\n```', re.DOTALL)

        code_files = []
        # A bare filename with no markdown decoration at all (e.g. a
        # docstring's first line naming its own file) shouldn't count as
        # a header - only lines that are actually formatted as one do.
        headers = [
            m for m in header_pattern.finditer(response_text)
            if m.group(0).strip() != m.group(1)
        ]
        for idx, header_match in enumerate(headers):
            filename = header_match.group(1)
            section_start = header_match.end()
            section_end = headers[idx + 1].start() if idx + 1 < len(headers) else len(response_text)
            section_text = response_text[section_start:section_end]

            fence_match = fence_pattern.search(section_text)
            if fence_match:
                code_files.append({
                    'filename': filename,
                    'code': fence_match.group(1)
                })

        return {
            'files': code_files,
            'total_files': len(code_files)
        }


class OpportunityAdvisor:
    """Surface opportunities beyond the literal automation request - other
    agents, systems, and AI assistance that could help this client - drawing
    on patterns noticed across past projects."""

    def __init__(self):
        self.client = client

    async def suggest(self, requirements: dict, architecture: dict, memory_digest: str) -> dict:
        prompt = f"""You are a consultant who has helped many small businesses adopt AI and automation. A client's transcript has already been analyzed, and one focused automation system is already being scoped for them. Now think more broadly about what else could help this specific client.

REQUIREMENTS (what the client explicitly asked for):
{json.dumps(requirements, indent=2)}

SYSTEM ALREADY BEING BUILT:
{json.dumps(architecture, indent=2)}

PATTERNS FROM PAST CLIENT PROJECTS (context only - use if genuinely relevant to this client, don't force a fit):
{memory_digest}

Beyond what this client explicitly asked for, identify additional opportunities based on their business type and pain points. Consider:
- Additional AI agents (e.g. a scheduling agent, a research agent, a follow-up agent)
- Additional systems (e.g. a CRM, a content pipeline, a reporting dashboard)
- AI assistants (e.g. an admin assistant, a customer-facing chatbot)
- Any other automation, tooling, or process opportunity that would meaningfully help this specific business

Return a JSON object with:
1. additional_agents: list of {{"name": str, "description": str, "why": str}}
2. additional_systems: list of {{"name": str, "description": str, "why": str}}
3. ai_assistants: list of {{"name": str, "description": str, "why": str}}
4. other_opportunities: list of {{"name": str, "description": str, "why": str}}
5. next_steps: ordered list of {{"step": str, "rationale": str}} - a prioritized sequence for what to build or discuss next with this client

Be specific to this client's business and pain points, not generic boilerplate. Each list should have 2-5 items."""

        message = self.client.messages.create(
            model="claude-sonnet-5",
            thinking={"type": "disabled"},
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )

        response_text = next((block.text for block in message.content if block.type == "text"), "")

        try:
            if "```json" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                json_str = response_text.split("```")[1].split("```")[0]
            else:
                json_str = response_text

            opportunities = json.loads(json_str)
        except Exception:
            opportunities = {
                "raw_suggestions": response_text,
                "additional_agents": [],
                "additional_systems": [],
                "ai_assistants": [],
                "other_opportunities": [],
                "next_steps": []
            }

        return opportunities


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
    transcript = file_path.read_text(encoding="utf-8")
    
    # Analyze
    analyzer = TranscriptAnalyzer()
    requirements = await analyzer.analyze(transcript)
    
    # Design architecture
    architect = AutomationArchitect()
    architecture = await architect.design(requirements)
    
    # Generate code
    generator = CodeGenerator()
    code = await generator.generate(architecture, requirements)

    # Surface broader opportunities, informed by past projects
    memory_digest = load_memory_digest()
    advisor = OpportunityAdvisor()
    opportunities = await advisor.suggest(requirements, architecture, memory_digest)

    # Create project
    project_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_dir = PROJECTS_DIR / project_id
    project_dir.mkdir()

    # Save all data
    with open(project_dir / "requirements.json", "w", encoding="utf-8") as f:
        json.dump(requirements, f, indent=2)

    with open(project_dir / "architecture.json", "w", encoding="utf-8") as f:
        json.dump(architecture, f, indent=2)

    with open(project_dir / "opportunities.json", "w", encoding="utf-8") as f:
        json.dump(opportunities, f, indent=2)

    # Save generated code
    code_dir = project_dir / "code"
    code_dir.mkdir()

    for file_data in code['files']:
        file_path = code_dir / file_data['filename']
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(file_data['code'])

    # Remember this project so future suggestions can draw on it
    write_memory_note({
        "project_id": project_id,
        "client_name": requirements.get("client_name", "Unknown"),
        "business_type": requirements.get("business_type", "Unknown"),
        "pain_points": [_truncate(p) for p in (requirements.get("pain_points") or [])[:5]],
        "opportunity_names": extract_opportunity_names(opportunities)[:8],
        "timestamp": datetime.now().isoformat()
    })

    return {
        "project_id": project_id,
        "requirements": requirements,
        "architecture": architecture,
        "opportunities": opportunities,
        "code_files": [file_data['filename'] for file_data in code['files']]
    }


@app.get("/api/project/{project_id}")
async def get_project(project_id: str):
    """Get project details"""
    project_dir = PROJECTS_DIR / project_id
    
    if not project_dir.exists():
        raise HTTPException(status_code=404, detail="Project not found")
    
    with open(project_dir / "requirements.json", encoding="utf-8") as f:
        requirements = json.load(f)
    
    with open(project_dir / "architecture.json", encoding="utf-8") as f:
        architecture = json.load(f)

    opportunities_path = project_dir / "opportunities.json"
    if opportunities_path.exists():
        with open(opportunities_path, encoding="utf-8") as f:
            opportunities = json.load(f)
    else:
        opportunities = {}

    code_files = list((project_dir / "code").glob("*"))

    return {
        "project_id": project_id,
        "requirements": requirements,
        "architecture": architecture,
        "opportunities": opportunities,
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
    
    with open(project_dir / "requirements.json", encoding="utf-8") as f:
        requirements = json.load(f)
    
    with open(project_dir / "architecture.json", encoding="utf-8") as f:
        architecture = json.load(f)
    
    project_data = {
        "requirements": requirements,
        "architecture": architecture
    }
    
    html = generate_welcome_packet(project_data)
    
    # Save to file
    packet_path = project_dir / "welcome_packet.html"
    with open(packet_path, "w", encoding="utf-8") as f:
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
                with open(project_dir / "requirements.json", encoding="utf-8") as f:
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
