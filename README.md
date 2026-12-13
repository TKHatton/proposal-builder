# 🚀 Proposal Builder - Client Automation Pipeline

Transform discovery calls into delivered automation systems in minutes, not days.

## What It Does

Proposal Builder takes your meeting transcripts and automatically:
1. **Analyzes** the conversation to extract client requirements
2. **Designs** a Python-based automation architecture
3. **Generates** production-ready code
4. **Creates** a beautiful welcome packet for clients
5. **Packages** everything for delivery

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Add your Anthropic API key to .env

# Run the app
python src/main.py
```

Open http://localhost:8000 in your browser.

## How to Use

1. **Record your discovery call** using Fathom, Granola, or any transcription service
2. **Export the transcript** as a text file
3. **Upload to SignalFlow** - drag and drop or click to browse
4. **Review the analysis** - pain points, current tools, desired automations
5. **Download the package** - complete code + welcome packet
6. **Deliver to client** - they get a professional automation system

## What Gets Generated

For each client project, SignalFlow creates:

### Analysis
- Client information
- Pain points identified
- Current tools in use
- Desired automations
- Priority features

### Architecture
- System design
- Tech stack recommendations
- API integrations needed
- Implementation phases
- Estimated hours

### Code
- `main.py` - Entry point with CLI
- `config.py` - Configuration management
- `automations.py` - Core automation functions
- `utils.py` - Helper functions
- `requirements.txt` - Dependencies
- `README.md` - Setup instructions

### Client Deliverables
- Welcome packet (HTML)
- Setup guide
- Usage documentation
- Support contact info

## Example Use Cases

**Voice Receptionist**
- Transcribe voicemails
- Send SMS/email summaries
- Route urgent messages

**Client Follow-up**
- Track last contact date
- Send personalized check-ins
- Schedule re-engagement

**Content Creation**
- Generate weekly newsletters
- Create social media posts
- Draft blog content

**Daily Briefings**
- Morning task summaries
- Priority alerts
- Calendar overview

## Tech Stack

- **FastAPI** - Web framework
- **Claude 3.5 Sonnet** - AI analysis and code generation
- **Python** - Automation code
- **HTML/CSS** - Client-facing packets

## Configuration

Edit `.env`:
```
ANTHROPIC_API_KEY=sk-ant-...
```

## API Endpoints

- `GET /` - Main dashboard
- `POST /api/upload-transcript` - Process transcript
- `GET /api/projects` - List all projects
- `GET /api/project/{id}` - Get project details
- `GET /api/project/{id}/download` - Download code package
- `GET /api/project/{id}/welcome-packet` - Generate welcome packet

## Future Enhancements

- [ ] Client intake form
- [ ] Automated testing
- [ ] Evaluation metrics
- [ ] Support bot integration
- [ ] Client dashboard
- [ ] Multi-agent pipelines
- [ ] Voice-to-transcript integration

## Parking Lot

- **Stripe payment link on the proposal page.** Parked 2026-09-11: not
  worth building until the workflow has run with paying clients, since pricing
  is a negotiated total rather than a fixed number and a static Stripe link
  doesn't map to that cleanly. Revisit once about 4 clients have gone through
  this system. When it's time, the simplest fit is a single Stripe Payment
  Link with "customer can adjust the amount" turned on, added as a button
  next to Download PDF / Draft email on the proposal page.

## For Tomorrow's Meeting

This is ready to demo:
1. Upload any transcript
2. Show the analysis
3. Download the generated code
4. Present the welcome packet

The entire pipeline runs in under 2 minutes.
