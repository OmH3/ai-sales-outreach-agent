# 🤖 AI Sales Outreach Agent

An intelligent multi-agent system that analyzes leads, generates personalized cold emails, scores lead quality, and suggests follow-up strategies using LangGraph and Groq's Llama 3 model.

## 🎯 Features

- **Lead Analysis**: Intelligent extraction of pain points and business context
- **Personalized Email Generation**: Context-aware cold email creation
- **Lead Scoring**: ML-powered quality scoring (0-10 scale)
- **Follow-up Strategy**: Multi-touch cadence recommendations
- **Agent Orchestration**: Multi-step reasoning with LangGraph

## 🏗️ Architecture

```
User Input → Orchestrator → Lead Analyzer → Email Generator → Strategy Planner → Results
                    ↓
          [Tool Calling Layer]
                    ↓
     Pain Points | Company Analysis | Lead Scoring
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone repository
cd sales_outreach_agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your GROQ_API_KEY
# Get your API key from: https://console.groq.com/
```

### 3. Run FastAPI Backend

```bash
python scripts/run_api.py
# API available at: http://localhost:8000
# Docs at: http://localhost:8000/docs
```

### 4. Run Streamlit Frontend

```bash
python scripts/run_streamlit.py
# UI available at: http://localhost:8501
```

## 📊 Example Usage

```python
import asyncio
from app.agents.orchestrator import SalesOrchestrator
from app.models.lead import LeadInput

async def main():
    orchestrator = SalesOrchestrator()

    lead = LeadInput(
        name="Alex Chen",
        role="Head of Sales",
        company="TechFlow CRM",
        industry="B2B SaaS",
        company_size="50 employees",
        bio="Scaling sales operations at fast-growing CRM platform"
    )

    result = await orchestrator.process_lead(lead)
    print(f"Generated Email:\n{result.email}")
    print(f"Lead Score: {result.lead_score.overall_score}/10")

if __name__ == "__main__":
    asyncio.run(main())
```

## 🧪 Tech Stack

- **LLM**: Llama 3.1 (70B) via Groq
- **Framework**: LangGraph + LangChain
- **Backend**: FastAPI
- **Frontend**: Streamlit
- **Tools**: Function calling, agentic workflows

## 📁 Project Structure

```
sales_outreach_agent/
├── app/                    # Core application
│   ├── agents/            # Agent orchestration (LangGraph)
│   ├── tools/             # Function calling tools
│   ├── services/          # Business logic services
│   ├── models/            # Pydantic data models
│   ├── core/              # Config & Prompts
│   ├── utils/             # Utilities
│   └── api/               # FastAPI endpoints
├── frontend/              # Streamlit UI
├── scripts/               # Utility scripts
├── tests/                 # Test suite
└── data/                  # Examples & templates
```

## 🧠 Agent Workflow


**Input**: Head of Sales at 50-person B2B SaaS CRM

**Lead Score**: 8.6/10 (High Intent)

**Generated Email**:
```
Subject: Scaling sales pipeline at TechFlow CRM

Hi Alex,

I noticed you're scaling operations at TechFlow CRM. Many sales leaders 
at 50-person SaaS companies hit pipeline visibility challenges around 
this growth stage...
```

**Follow-up Strategy**:
- Day 3: Case study share
- Day 7: Value comparison
- Day 12: Soft close with demo offer

## 🔬 Development

```bash
# Run tests
pytest

# Format code
black app/ frontend/ tests/

# Lint
ruff check app/

# Test agent flow
python scripts/test_agent.py
```

## 🐳 Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# Check logs
docker-compose logs -f
```

## 📝 Resume Bullet Points

- Built multi-agent sales automation system using **LangGraph** for orchestrated lead analysis, email generation, and follow-up strategy planning
- Implemented **tool-calling workflows** with function orchestration for dynamic lead scoring and personalization (0-10 scale)
- Designed business-aware **prompt engineering pipelines** adapting to company size, industry, and role context
- Deployed production **FastAPI + Streamlit** stack with async agent execution and real-time results

## 🤝 Contributing
Hi Alex,

I noticed you're scaling operations at TechFlow CRM. Many sales leaders 
at 50-person SaaS companies hit pipeline visibility challenges around 
this growth stage...

🤝 Contributing
Contributions welcome! This is a portfolio project demonstrating agentic AI systems.

📄 License
MIT License - feel free to use for learning and portfolios.