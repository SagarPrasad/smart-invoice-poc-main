# Documentation Index

This document provides a clear guide to all documentation files and their purposes to avoid redundancy and ensure easy navigation.

## Getting Started Flow

**New to the project?** Follow this sequence:

1. **[README.md](README.md)** - Start here! Project overview and quick reference
2. **[GETTING_STARTED.md](GETTING_STARTED.md)** - First-time user guide with automated setup (⭐ Recommended)
3. **[QUICK_START.md](QUICK_START.md)** - Alternative: Manual step-by-step setup
4. **[ARCHITECTURE.md](ARCHITECTURE.md)** - Understand the system design and architecture
5. **[QUICK_COMMANDS.md](QUICK_COMMANDS.md)** - Essential commands for daily use

**Quick Setup**: Run `./setup.sh` for automated setup (handles everything automatically)

---

## Workshop Participants

**🎓 Attending a workshop?** Start here:

**[WORKSHOP_PREP.md](WORKSHOP_PREP.md)** - Pre-workshop preparation guide
- What to read before the workshop (minimal!)
- Setup instructions
- What we'll cover during the presentation
- Troubleshooting tips

**Goal**: Get the app running in 30 minutes, then we'll dive deep together!

---

## Core Documentation

### 1. [README.md](README.md)
**Purpose**: Main entry point and quick reference  
**Contains**:
- Project overview
- Quick start (Docker and manual)
- API documentation summary
- Basic troubleshooting
- Links to detailed docs

**When to use**: First time setup, quick API reference

**📖 Read First**: This is your starting point

---

### 2. [GETTING_STARTED.md](GETTING_STARTED.md) ⭐
**Purpose**: First-time user guide with automated setup  
**Contains**:
- Automated setup using `setup.sh` script
- Manual setup alternative
- Common issues and quick fixes
- First steps after setup
- Daily usage commands

**When to use**: First-time setup (recommended starting point)

**📖 Read Second**: After reading README.md

**🔗 See Also**: [QUICK_START.md](QUICK_START.md) for detailed manual setup

---

### 3. [QUICK_START.md](QUICK_START.md)
**Purpose**: Manual step-by-step setup guide  
**Contains**:
- Detailed Docker setup instructions
- Model pulling steps
- Verification steps
- Common troubleshooting
- Clean restart procedures

**When to use**: Manual setup, detailed procedures, clean restart

**📖 Read Alternative**: If you prefer manual setup over automated script

---

### 4. [ARCHITECTURE.md](ARCHITECTURE.md)
**Purpose**: Comprehensive system architecture and design  
**Contains**:
- System overview and architecture diagrams
- Technology stack details
- Component architecture
- Data flow diagrams
- Sequence diagrams (Mermaid)
- **All use cases (UC-1 through UC-10)**
- API reference (complete)
- Test cases overview
- Deployment architecture
- Pattern generalization for other verticals
- Best practices

**When to use**: Understanding system design, use cases, architecture decisions

**📖 Read Third**: To understand how the system works

---

## Operational Documentation

### 5. [QUICK_COMMANDS.md](QUICK_COMMANDS.md)
**Purpose**: Quick reference for daily operations  
**Contains**:
- Essential commands (start/stop, logs, status)
- Common debugging commands
- Emergency commands

**When to use**: Daily operations, quick command lookup

**🔗 See Also**: [OPERATIONS.md](OPERATIONS.md) for detailed procedures

---

### 6. [OPERATIONS.md](OPERATIONS.md)
**Purpose**: Comprehensive operations guide  
**Contains**:
- Detailed service management
- Log viewing procedures
- Error detection methods
- Debugging commands
- API endpoint testing

**When to use**: Deep troubleshooting, operational procedures

**🔗 See Also**: [DOCKER_TROUBLESHOOTING.md](DOCKER_TROUBLESHOOTING.md) for Docker-specific issues

---

### 7. [DOCKER_TROUBLESHOOTING.md](DOCKER_TROUBLESHOOTING.md)
**Purpose**: Docker-specific troubleshooting  
**Contains**:
- Docker daemon issues
- Container health problems
- Port conflicts
- Volume issues

**When to use**: Docker-related problems

**🔗 See Also**: [OPERATIONS.md](OPERATIONS.md) for general troubleshooting

---

## Testing & Verification

### 8. [TEST_CASES.md](TEST_CASES.md)
**Purpose**: Detailed test cases and verification procedures  
**Contains**:
- All test cases (TC-1 through TC-17)
- Test steps and expected results
- Test commands
- Pass criteria

**When to use**: Testing, QA, verification

**🔗 See Also**: [ARCHITECTURE.md](ARCHITECTURE.md) for test case overview

---

### 9. [PRE_DOCKER_CHECKLIST.md](PRE_DOCKER_CHECKLIST.md)
**Purpose**: Pre-deployment verification checklist  
**Contains**:
- Pre-flight checks
- Testing checklist
- API verification
- Feature verification

**When to use**: Before deploying, verification

**🔗 See Also**: [TEST_CASES.md](TEST_CASES.md) for detailed test procedures

---

### 10. [FINAL_CHECKLIST.md](FINAL_CHECKLIST.md)
**Purpose**: Final project closure checklist  
**Contains**:
- Documentation completeness verification
- Use cases coverage
- Data feed availability

**When to use**: Project closure, final verification

---

## Feature Documentation

### 11. [ESCALATION_FEATURE.md](ESCALATION_FEATURE.md)
**Purpose**: Escalation feature documentation  
**Contains**:
- Feature overview
- API endpoints
- UI changes
- Test cases
- Verification checklist

**When to use**: Understanding escalation functionality

**🔗 See Also**: [ARCHITECTURE.md#use-cases](ARCHITECTURE.md#use-cases) for UC-5: Escalate Invoice

---

### 12. [AUDIT_TRAIL_FEATURE.md](AUDIT_TRAIL_FEATURE.md)
**Purpose**: Audit trail/governance feature documentation  
**Contains**:
- Feature overview
- Event types tracked
- Governance benefits
- Test cases
- Verification checklist

**When to use**: Understanding audit trail functionality

**🔗 See Also**: [ARCHITECTURE.md#use-cases](ARCHITECTURE.md#use-cases) for UC-7: View Audit Trail

---

### 13. [PENDING_REVIEW_FEATURE.md](PENDING_REVIEW_FEATURE.md)
**Purpose**: Pending review and approval workflow details  
**Contains**:
|- Pending review workflow overview
|- API endpoints (get pending, approve, deny)
|- UI components (pending page, approve/deny buttons)
|- Seed data information
|- Test cases reference
|- Business logic and status transitions
|- Integration points

**When to use**: Understanding pending review and approval functionality

**🔗 See Also**: [ARCHITECTURE.md#use-cases](ARCHITECTURE.md#use-cases) for UC-8, UC-9, UC-10: Pending Review Use Cases

---

## Workshop & Learning

### 14. [WORKSHOP_PREP.md](WORKSHOP_PREP.md) 🎓
**Purpose**: Pre-workshop preparation guide for workshop participants  
**Contains**:
- What to read before the workshop (minimal setup)
- Setup verification steps
- What will be covered during the presentation
- Troubleshooting for setup issues
- Post-workshop reference guide

**When to use**: Before attending a workshop, preparing for presentation

**📖 Read First**: If you're attending a workshop

---

## Security & Development

### 15. [SECURITY.md](SECURITY.md) 🔒
**Purpose**: Security guidelines and pre-commit checklist  
**Contains**:
- What's safe/unsafe to commit
- Pre-commit checklist
- Environment variable guidelines
- Security best practices
- Handling accidentally committed secrets
- Automated security checks

**When to use**: Before committing code, security review

**📖 Read Before**: Your first commit

---

## Supporting Documentation

### 16. [WORKFLOW_DIAGRAM.md](WORKFLOW_DIAGRAM.md)
**Purpose**: Visual workflow representation  
**Contains**:
- Mermaid diagram of workflow
- Node descriptions

**When to use**: Understanding workflow visually

**🔗 See Also**: [ARCHITECTURE.md#data-flow](ARCHITECTURE.md#data-flow) for detailed data flow

---

### 17. [GRAPH_VISUALIZATION.md](GRAPH_VISUALIZATION.md)
**Purpose**: LangGraph visualization guide  
**Contains**:
- How to view graph structure
- Visualization tools

**When to use**: Understanding LangGraph structure

**🔗 See Also**: [ai-service/VIEW_GRAPH.md](ai-service/VIEW_GRAPH.md) for implementation details

---

### 18. [INSTALL_MERMAID_EXTENSION.md](INSTALL_MERMAID_EXTENSION.md)
**Purpose**: Guide for installing Mermaid extension  
**Contains**:
- VS Code extension installation
- Mermaid diagram viewing

**When to use**: Setting up Mermaid diagram viewing in IDE

---

## Service-Specific Documentation

### 20. [ai-service/README.md](ai-service/README.md)
**Purpose**: AI service backend documentation  
**Contains**:
- Backend setup instructions
- API endpoints
- Architecture details
- Data storage information

**When to use**: Working with the backend service

---

### 21. [ai-service/VIEW_GRAPH.md](ai-service/VIEW_GRAPH.md)
**Purpose**: Guide for viewing LangGraph workflow  
**Contains**:
- Visualization methods
- Graph inspection tools
- Mermaid diagram generation

**When to use**: Understanding or debugging the LangGraph workflow

**🔗 See Also**: [GRAPH_VISUALIZATION.md](GRAPH_VISUALIZATION.md) for general visualization guide

---

### 22. [ai-service/setup_instructions.md](ai-service/setup_instructions.md)
**Purpose**: Setup instructions for resolving IDE import warnings  
**Contains**:
- Virtual environment setup
- Python interpreter selection
- Import verification

**When to use**: Resolving yellow underlines in IDE

---

## Documentation Redundancy Strategy

### Avoided Redundancy
- **Quick Start**: Only in QUICK_START.md (referenced from README)
- **Commands**: QUICK_COMMANDS.md for quick ref, OPERATIONS.md for details
- **Use Cases**: Only in ARCHITECTURE.md (comprehensive)
- **API Docs**: README.md has summary, ARCHITECTURE.md has full reference
- **Test Cases**: Only in TEST_CASES.md (detailed)

### Cross-References
- README.md links to detailed docs
- QUICK_COMMANDS.md links to OPERATIONS.md
- Feature docs link to ARCHITECTURE.md for use cases

---

## Use Cases Coverage

All use cases are documented in **[ARCHITECTURE.md#use-cases](ARCHITECTURE.md#use-cases)**:

- **UC-1**: Generate Invoice from Billable Event
- **UC-2**: View Invoice Dashboard
- **UC-3**: Review Flagged Invoice
- **UC-4**: View Invoice Details
- **UC-5**: Escalate Invoice → See [ESCALATION_FEATURE.md](ESCALATION_FEATURE.md)
- **UC-6**: View Escalated Invoices
- **UC-7**: View Audit Trail → See [AUDIT_TRAIL_FEATURE.md](AUDIT_TRAIL_FEATURE.md)
- **UC-8**: Approve Pending Invoice → See [PENDING_REVIEW_FEATURE.md](PENDING_REVIEW_FEATURE.md)
- **UC-9**: Deny Pending Invoice → See [PENDING_REVIEW_FEATURE.md](PENDING_REVIEW_FEATURE.md)
- **UC-10**: View Pending Invoices → See [PENDING_REVIEW_FEATURE.md](PENDING_REVIEW_FEATURE.md)

---

## Data Feed Verification

### Available Data Feeds

1. **Billable Events** (`/ai-service/data/events.json`)
   - 5 sample events
   - Various customers and services
   - Ready for processing

2. **Historical Invoices** (`/ai-service/data/invoices.json`)
   - Sample invoices for testing
   - Various statuses (approved, flagged, escalated)
   - Customer history for fraud detection

3. **Logs** (`/ai-service/logs/YYYY-MM-DD.jsonl`)
   - Daily log files
   - JSONL format
   - Audit trail data

### Data Feed Endpoints

- `GET /api/events` - Returns all billable events
- `GET /api/invoices` - Returns all invoices
- `GET /api/invoices/pending/list` - Returns pending invoices
- `POST /api/invoices/{id}/approve` - Approves pending invoice
- `POST /api/invoices/{id}/deny` - Denies pending invoice
- `GET /api/invoices/{id}/trace` - Returns audit trail

---

## Quick Navigation

### By Task

**🚀 First Time Setup**:  
[README.md](README.md) → [GETTING_STARTED.md](GETTING_STARTED.md) (or run `./setup.sh`)

**🎓 Workshop Participants**:  
[WORKSHOP_PREP.md](WORKSHOP_PREP.md) → Setup in 30 min, then we'll dive deep together!

**📐 Understanding System**:  
[ARCHITECTURE.md](ARCHITECTURE.md) → [WORKFLOW_DIAGRAM.md](WORKFLOW_DIAGRAM.md) → [GRAPH_VISUALIZATION.md](GRAPH_VISUALIZATION.md)

**⚙️ Daily Operations**:  
[QUICK_COMMANDS.md](QUICK_COMMANDS.md) → [OPERATIONS.md](OPERATIONS.md)

**🔧 Troubleshooting**:  
[OPERATIONS.md](OPERATIONS.md) → [DOCKER_TROUBLESHOOTING.md](DOCKER_TROUBLESHOOTING.md)

**✅ Testing & Verification**:  
[TEST_CASES.md](TEST_CASES.md) → [PRE_DOCKER_CHECKLIST.md](PRE_DOCKER_CHECKLIST.md) → [FINAL_CHECKLIST.md](FINAL_CHECKLIST.md)

**🎯 Features**:  
[ESCALATION_FEATURE.md](ESCALATION_FEATURE.md) | [AUDIT_TRAIL_FEATURE.md](AUDIT_TRAIL_FEATURE.md)

### By Document Type

**Core Docs**: [README.md](README.md), [GETTING_STARTED.md](GETTING_STARTED.md), [ARCHITECTURE.md](ARCHITECTURE.md), [TEST_CASES.md](TEST_CASES.md)  
**Workshop**: [WORKSHOP_PREP.md](WORKSHOP_PREP.md)  
**Operations**: [QUICK_START.md](QUICK_START.md), [QUICK_COMMANDS.md](QUICK_COMMANDS.md), [OPERATIONS.md](OPERATIONS.md), [DOCKER_TROUBLESHOOTING.md](DOCKER_TROUBLESHOOTING.md)  
**Security**: [SECURITY.md](SECURITY.md)  
**Features**: [ESCALATION_FEATURE.md](ESCALATION_FEATURE.md), [AUDIT_TRAIL_FEATURE.md](AUDIT_TRAIL_FEATURE.md), [PENDING_REVIEW_FEATURE.md](PENDING_REVIEW_FEATURE.md)  
**Reference**: [ARCHITECTURE.md](ARCHITECTURE.md) (includes exemplar patterns), [WORKFLOW_DIAGRAM.md](WORKFLOW_DIAGRAM.md), [GRAPH_VISUALIZATION.md](GRAPH_VISUALIZATION.md)

---

## Setup Scripts & Tools

### [setup.sh](setup.sh) 🚀
**Purpose**: Automated setup script  
**Contains**:
- Prerequisites checking (Docker, ports)
- Automatic service startup
- Ollama model download and configuration
- Health checks and verification
- Color-coded output and error handling

**When to use**: First-time setup, automated configuration

**Usage**: `./setup.sh`

**🔗 See Also**: [GETTING_STARTED.md](GETTING_STARTED.md) for manual setup alternative

