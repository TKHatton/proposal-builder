"""
Welcome Packet Generator
Creates beautiful HTML packets for clients
"""

from datetime import datetime
import json


def generate_welcome_packet(project_data: dict) -> str:
    """Generate a beautiful HTML welcome packet"""
    
    req = project_data.get('requirements', {})
    arch = project_data.get('architecture', {})
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome to Your New Automation System</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
        }}
        
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 60px 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 1.2em;
            opacity: 0.9;
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .section {{
            margin: 40px 0;
            padding: 30px;
            background: #f8f9ff;
            border-radius: 12px;
            border-left: 4px solid #667eea;
        }}
        
        .section h2 {{
            color: #667eea;
            margin-bottom: 20px;
            font-size: 1.8em;
        }}
        
        .section h3 {{
            color: #764ba2;
            margin: 20px 0 10px;
            font-size: 1.3em;
        }}
        
        ul {{
            margin: 15px 0;
            padding-left: 25px;
        }}
        
        li {{
            margin: 10px 0;
        }}
        
        .highlight {{
            background: #fff3cd;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #ffc107;
            margin: 20px 0;
        }}
        
        .highlight strong {{
            color: #856404;
        }}
        
        .steps {{
            counter-reset: step-counter;
            list-style: none;
            padding-left: 0;
        }}
        
        .steps li {{
            counter-increment: step-counter;
            margin: 20px 0;
            padding: 20px;
            background: white;
            border-radius: 8px;
            position: relative;
            padding-left: 70px;
        }}
        
        .steps li::before {{
            content: counter(step-counter);
            position: absolute;
            left: 20px;
            top: 50%;
            transform: translateY(-50%);
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            width: 35px;
            height: 35px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 1.2em;
        }}
        
        .footer {{
            background: #333;
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .footer p {{
            margin: 10px 0;
        }}
        
        .contact-box {{
            background: white;
            color: #333;
            padding: 30px;
            border-radius: 12px;
            margin: 30px auto;
            max-width: 600px;
        }}
        
        .contact-box h3 {{
            color: #667eea;
            margin-bottom: 15px;
        }}
        
        code {{
            background: #f0f0f0;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
        }}
        
        .tech-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }}
        
        .tech-item {{
            background: white;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
            border: 2px solid #e0e0e0;
        }}
        
        .tech-item strong {{
            display: block;
            color: #667eea;
            margin-bottom: 5px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 Welcome to Your New Automation System</h1>
            <p>Custom-built for {req.get('client_name', 'Your Business')}</p>
        </div>
        
        <div class="content">
            <div class="section">
                <h2>📋 What We Built For You</h2>
                <p>Based on our discovery call, we've created a comprehensive automation system that addresses your key challenges:</p>
                
                <h3>Your Pain Points</h3>
                <ul>
                    {"".join(f"<li>{point}</li>" for point in req.get('pain_points', []))}
                </ul>
                
                <h3>Your Solution: {arch.get('system_name', 'Automation System')}</h3>
                <p>This system will automate your workflows and save you significant time every week.</p>
            </div>
            
            <div class="section">
                <h2>⚙️ How It Works</h2>
                <ol class="steps">
                    <li>
                        <strong>Upload Meeting Transcript</strong><br>
                        After each client meeting, simply upload the transcript or notes to the system
                    </li>
                    <li>
                        <strong>Automatic Processing</strong><br>
                        The system extracts key information, creates tasks, and updates all your tools
                    </li>
                    <li>
                        <strong>Client Follow-up</strong><br>
                        Automatic summary emails are sent to clients with action items
                    </li>
                    <li>
                        <strong>Task Creation</strong><br>
                        Tasks are automatically created in Asana and assigned to team members
                    </li>
                    <li>
                        <strong>CRM Updates</strong><br>
                        HubSpot is updated with the latest client interactions
                    </li>
                </ol>
            </div>
            
            <div class="section">
                <h2>🛠️ Technology Stack</h2>
                <p>Your system is built with modern, reliable technologies:</p>
                
                <div class="tech-grid">
                    {"".join(f"<div class='tech-item'><strong>{tech}</strong></div>" for tech in arch.get('tech_stack', []))}
                </div>
                
                <h3>API Integrations</h3>
                <ul>
                    {"".join(f"<li>{integration}</li>" for integration in arch.get('api_integrations', []))}
                </ul>
            </div>
            
            <div class="highlight">
                <strong>💡 Time Savings:</strong> Based on your current workflow, this system will save you approximately 15-20 hours per week across your team.
            </div>
            
            <div class="section">
                <h2>🚀 Getting Started</h2>
                <ol class="steps">
                    <li>
                        <strong>Install Dependencies</strong><br>
                        Run <code>pip install -r requirements.txt</code> in the project directory
                    </li>
                    <li>
                        <strong>Configure API Keys</strong><br>
                        Add your API keys to the <code>.env</code> file (see README for details)
                    </li>
                    <li>
                        <strong>Run the System</strong><br>
                        Execute <code>python main.py</code> to start the automation
                    </li>
                    <li>
                        <strong>Test with Sample Data</strong><br>
                        Use the included sample transcript to verify everything works
                    </li>
                    <li>
                        <strong>Go Live</strong><br>
                        Start uploading your real meeting transcripts
                    </li>
                </ol>
            </div>
            
            <div class="section">
                <h2>📚 Documentation</h2>
                <p>Detailed documentation is included in the <code>README.md</code> file in your project folder. It covers:</p>
                <ul>
                    <li>Complete setup instructions</li>
                    <li>Configuration options</li>
                    <li>Usage examples</li>
                    <li>Troubleshooting guide</li>
                    <li>API reference</li>
                </ul>
            </div>
            
            <div class="contact-box">
                <h3>🤝 Need Help?</h3>
                <p>We're here to support you! If you have any questions or need assistance:</p>
                <ul>
                    <li><strong>Email:</strong> support@signalflow.ai</li>
                    <li><strong>Response Time:</strong> Within 24 hours</li>
                    <li><strong>Support Includes:</strong> Setup assistance, troubleshooting, and minor adjustments</li>
                </ul>
            </div>
            
            <div class="section">
                <h2>📊 What's Next?</h2>
                <p>After you've had a chance to use the system for a few weeks, we'll schedule a follow-up call to:</p>
                <ul>
                    <li>Review how it's working for you</li>
                    <li>Gather feedback and suggestions</li>
                    <li>Discuss any additional automations you might need</li>
                    <li>Explore advanced features</li>
                </ul>
            </div>
        </div>
        
        <div class="footer">
            <h3>Thank you for choosing SignalFlow!</h3>
            <p>We're excited to help you automate your business and focus on what matters most.</p>
            <p style="margin-top: 20px; font-size: 0.9em; opacity: 0.8;">
                Generated on {datetime.now().strftime('%B %d, %Y')}<br>
                Powered by SignalFlow Client Automation Pipeline
            </p>
        </div>
    </div>
</body>
</html>"""
    
    return html
