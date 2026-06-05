# AI Compiler for Application Generation

A production-oriented system that behaves like a software compiler, transforming Natural Language Specifications into fully Executable Application Configurations using a multi-stage pipeline.

## System Prerequisites

To run this project, you need the following installed on your machine:
1. [Docker Desktop](https://www.docker.com/products/docker-desktop) (Make sure it is running)
2. An API Key from an LLM provider (Gemini, OpenAI, or Anthropic)

---

## Step-by-Step Execution Guide

### 1. Set up Environment Variables
First, you need to configure your API keys so the compiler engine can use the LLM.
1. Open the project folder: `C:\Users\sukar\Desktop\W project antigravity`
2. Locate the `.env.example` file.
3. Rename `.env.example` to exactly `.env`.
4. Open the `.env` file in a text editor and paste your API key next to your chosen provider. 
   - *Example:* `GEMINI_API_KEY=AIzaSyYourSecretKeyHere...`
5. Keep the `DEFAULT_LLM_PROVIDER=gemini` if you are using Gemini.

### 2. Start the Complete System via Docker
We have containerized the entire stack (PostgreSQL, Redis, FastAPI Backend, and Next.js Frontend) so you don't need to manually install Node.js or Python.

1. Open PowerShell and navigate to the project directory:
   ```powershell
   cd "C:\Users\sukar\Desktop\W project antigravity"
   ```
2. Run the Docker Compose command to build and start all services:
   ```powershell
   docker-compose up --build
   ```
3. Wait a minute or two for the containers to download, build, and start. You will see logs scrolling by.

### 3. Access the Web Interface
Once the Docker containers are running smoothly:
1. Open your web browser and go to: **[http://localhost:3000](http://localhost:3000)**
2. You will see the **AI Application Compiler** dashboard.

### 4. Compile an Application
1. In the text area on the dashboard, enter an application prompt. 
   - *Example Prompt:* "Build a CRM with login, contacts, dashboard, role-based access, and premium plan with payments. Admins can see analytics."
2. Click **Compile Application**.
3. Wait for the engine to process the prompt through all the compiler stages: Intent Extraction -> Architecture -> Schemas -> Validation -> Repair -> Runtime Execution.
4. Once completed, the UI will populate with the generated JSON structures (Intent IR, DB Schema, API Schema, etc.) and Compilation Metrics.

### 5. Download the Executable Configuration
1. Click the **Download JSON** button on the results panel to save the final compiled application configuration.
2. The generated code logic will also be securely compiled and stored in the backend under `outputs/generated_app`.

---

## Running the Evaluation Framework
If you wish to test the system against the 20 pre-built datasets and edge cases without the UI:
1. Ensure your Python environment is set up (if you want to run it locally instead of Docker):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Run the evaluation script:
   ```powershell
   python -m evaluation.runner
   ```
3. It will test all prompts, handle validations/repairs, and output a metrics report showing the compiler's Success Rate and Average Latency.
