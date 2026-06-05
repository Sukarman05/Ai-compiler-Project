import os
import json
from compiler.schema.schemas import ExecutableConfig

class RuntimeGenerator:
    def __init__(self, output_dir: str = "outputs/generated_app"):
        self.output_dir = output_dir

    def generate(self, config: ExecutableConfig):
        # Create output directories
        os.makedirs(os.path.join(self.output_dir, "backend"), exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, "frontend", "src", "app"), exist_ok=True)
        
        self._generate_backend(config)
        self._generate_frontend(config)
        self._generate_docker(config)

    def _generate_backend(self, config: ExecutableConfig):
        # Generate a lightweight FastAPI app
        backend_dir = os.path.join(self.output_dir, "backend")
        
        # main.py
        with open(os.path.join(backend_dir, "main.py"), "w") as f:
            f.write("from fastapi import FastAPI\n")
            f.write("from pydantic import BaseModel\n\n")
            f.write("app = FastAPI(title='Generated App')\n\n")
            
            # Write endpoints
            for endpoint in config.api_schema.endpoints:
                route = endpoint.route
                method = endpoint.method.lower()
                
                # Dynamic request model
                if endpoint.request_schema:
                    f.write(f"class {method.capitalize()}{route.replace('/', '').capitalize()}Request(BaseModel):\n")
                    f.write("    pass # Add fields here based on schema\n\n")
                
                f.write(f"@app.{method}('{route}')\n")
                f.write(f"def handle_{method}_{route.replace('/', '_')}():\n")
                f.write(f"    # TODO: Implement DB logic for {route}\n")
                f.write("    return {'status': 'success'}\n\n")
                
        # requirements.txt
        with open(os.path.join(backend_dir, "requirements.txt"), "w") as f:
            f.write("fastapi\nuvicorn\npydantic\n")

    def _generate_frontend(self, config: ExecutableConfig):
        frontend_dir = os.path.join(self.output_dir, "frontend")
        
        # package.json
        with open(os.path.join(frontend_dir, "package.json"), "w") as f:
            f.write(json.dumps({
                "name": "generated-frontend",
                "scripts": {"dev": "next dev", "build": "next build", "start": "next start"},
                "dependencies": {"next": "15.0.0", "react": "19.0.0", "react-dom": "19.0.0"},
                "devDependencies": {"typescript": "^5", "tailwindcss": "^3.4.1", "postcss": "^8", "eslint": "^8", "eslint-config-next": "15.0.0", "@types/node": "^20", "@types/react": "^19", "@types/react-dom": "^19"}
            }, indent=2))
            
        # layout.tsx
        app_dir = os.path.join(frontend_dir, "src", "app")
        with open(os.path.join(app_dir, "layout.tsx"), "w") as f:
            f.write("export default function RootLayout({children}: {children: React.ReactNode}) { return (<html><body>{children}</body></html>); }")

        # page.tsx
        with open(os.path.join(app_dir, "page.tsx"), "w") as f:
            f.write("export default function Home() {\n")
            f.write("  return (\n    <main className=\"p-8\">\n")
            f.write("      <h1 className=\"text-3xl font-bold\">Generated Application</h1>\n")
            for page in config.ui_schema.pages:
                f.write(f"      <section>\n        <h2>{page.name}</h2>\n")
                for comp in page.components:
                    f.write(f"        <div>Component: {comp.name} ({comp.type})</div>\n")
                f.write("      </section>\n")
            f.write("    </main>\n  )\n}\n")
            
    def _generate_docker(self, config: ExecutableConfig):
        # Create a simple docker-compose to run the generated app
        with open(os.path.join(self.output_dir, "docker-compose.yml"), "w") as f:
            f.write("version: '3.8'\nservices:\n")
            f.write("  backend:\n    build: ./backend\n    ports:\n      - '8000:8000'\n")
            f.write("  frontend:\n    build: ./frontend\n    ports:\n      - '3000:3000'\n")
            
        # Dockerfiles
        with open(os.path.join(self.output_dir, "backend", "Dockerfile"), "w") as f:
            f.write("FROM python:3.11-slim\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install -r requirements.txt\nCOPY . .\nCMD [\"uvicorn\", \"main:app\", \"--host\", \"0.0.0.0\", \"--port\", \"8000\"]\n")
            
        with open(os.path.join(self.output_dir, "frontend", "Dockerfile"), "w") as f:
            f.write("FROM node:20-alpine\nWORKDIR /app\nCOPY package.json .\nRUN npm install\nCOPY . .\nCMD [\"npm\", \"run\", \"dev\"]\n")
