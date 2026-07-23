# Pre-College Career Success Coach

An interactive, multi-agent AI system built using the **Google Agent Development Kit (ADK)** to guide high school students in identifying optimal career paths and target colleges.

## Multi-Agent Architecture

This project utilizes a coordinated hierarchy of LLM agents and orchestration structures:

```
[User Chat] <--> 1. Conversationalist (Counselor LLM Agent)
                     |
                     v (Automatic hand-off when ready)
                 2. Student-Success (Profiling LLM Agent)
                     |
                     v (Starts sequential pipeline)
                 3. College Search Pipeline (Sequential Agent)
                     |
                     +---> 3a. Research Phase (Parallel Agent)
                     |         ├── Location Agent
                     |         ├── Career Fit Agent
                     |         ├── Financial Agent
                     |         └── Academic Agent
                     |
                     +---> 3b. Aggregator (LLM Agent)
                     |
                     +---> 3c. College Selector (LLM Agent)
```

1. **Conversationalist**: A warm, motivational career counselor. It conducts an open-ended interview to discover the student's true interests (probing the "Why" behind hobbies) and implicitly infers financial parameters.
2. **Student-Success**: Synthesizes the interview history into a structured `StudentProfile` (detailed interests, viable careers, inferred financial status, realistic/nudging academic standing).
3. **Research Phase**: Spawns 4 specialized agents in parallel to analyze Location options, Career options, Financial viability, and Academic requirements.
4. **Aggregator**: Compiles all parallel research into a single unified dossier.
5. **College Selector**: Selects exactly 3 recommended institutions: 1 Safe, 1 Target/Medium, and 1 Ambitious.

---

## Getting Started

### Prerequisites

* Python 3.10+ (Python 3.12 recommended)
* `uv` or `pip` package manager
* Gemini API Access (needs `GEMINI_API_KEY` set in your environment variables)

### Setup

1. **Create and Activate a Virtual Environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install google-adk**:
   Upgrade your `pip` version and install the local `google-adk` package in editable mode along with its dependencies:
   ```bash
   python -m pip install --upgrade pip
   pip install -e "/Users/pjiyer/Documents/AION SDKs/google_cloud_adk/adk-python"
   ```

3. **Configure API Key**:
   Export your Gemini API credentials:
   ```bash
   export GEMINI_API_KEY="your-api-key-here"
   ```

### Running the App

Start the interactive terminal chat:
```bash
python cli.py
```

* Type standard responses to interact with the Coach.
* Type `quit` or `exit` to close the conversation.
