"use client";

import { useState, useEffect } from "react";

const SAMPLE_PROMPTS = [
  "SaaS Marketplace with Stripe payments, vendor dashboard, buyer reviews, and RBAC.",
  "Healthcare CRM with patient records, doctor scheduling, secure auth, and HIPAA constraints.",
  "Internal HRMS tool for employee onboarding, document uploads, and payroll analytics."
];

const COMPILATION_STEPS = [
  "Extracting Intent & Ambiguity Resolution",
  "Designing System Architecture",
  "Generating Cross-Layer Schemas",
  "Running Validation & Auto-Repair Engine",
  "Finalizing Executable Configuration"
];

export default function Home() {
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState("");
  const [currentStep, setCurrentStep] = useState(-1);

  // Simulated Stepper Logic
  useEffect(() => {
    let interval: any;
    if (loading) {
      setCurrentStep(0);
      let step = 0;
      interval = setInterval(() => {
        step++;
        if (step < COMPILATION_STEPS.length - 1) {
          setCurrentStep(step);
        }
      }, 3000); // Advance every 3s
    } else {
      if (result) setCurrentStep(COMPILATION_STEPS.length); // All complete
    }
    return () => clearInterval(interval);
  }, [loading, result]);

  const handleCompile = async () => {
    setLoading(true);
    setError("");
    setResult(null);
    setCurrentStep(0);
    
    try {
      const res = await fetch("http://localhost:8000/api/compile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt }),
      });
      if (!res.ok) {
        throw new Error(`Compilation failed: ${await res.text()}`);
      }
      const data = await res.json();
      setResult(data);
    } catch (err: any) {
      setError(err.message);
      setCurrentStep(-1); // Reset stepper on error
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (!result) return;
    const blob = new Blob([JSON.stringify(result, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "compiled_app.json";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <main className="compiler-container">
      <header className="header">
        <h1>AI Application Compiler</h1>
        <p>Natural Language to Executable Software Configuration</p>
      </header>

      <section className="glass-panel input-section">
        <label>Application Specification Prompt</label>
        <textarea
          className="prompt-textarea"
          placeholder="Build a CRM with login, contacts, dashboard, role-based access, and premium plan with payments. Admins can see analytics."
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
        />
        
        <div className="sample-pills">
          {SAMPLE_PROMPTS.map((sample, i) => (
            <button key={i} className="pill-btn" onClick={() => setPrompt(sample)}>
              {sample.split(' ')[0]} {sample.split(' ')[1]}...
            </button>
          ))}
        </div>

        <div className="btn-container">
          <button
            onClick={handleCompile}
            disabled={loading || !prompt}
            className={`primary-btn ${loading ? 'loading' : ''}`}
          >
            {loading ? "" : "Compile Application"}
          </button>
        </div>
      </section>

      {/* Animated Stepper */}
      {loading && (
        <div className="stepper-container">
          {COMPILATION_STEPS.map((step, idx) => {
            const isActive = currentStep === idx;
            const isCompleted = currentStep > idx;
            return (
              <div key={idx} className={`step-item ${isActive ? 'active' : ''} ${isCompleted ? 'completed' : ''}`}>
                <div className="step-dot"></div>
                <span>{step}</span>
              </div>
            );
          })}
        </div>
      )}

      {error && (
        <div className="error-message">
          <strong>Error:</strong> {error}
        </div>
      )}

      {result && !loading && (
        <div className="results-container">
          <div className="glass-panel metrics-bar">
            <div>
              <h3>Compilation Metrics</h3>
              <div className="metrics-info">
                <span>Latency: <strong>{result.metrics.latency_seconds}s</strong></span>
                <span>Repairs: <strong>{result.metrics.repair_attempts}</strong></span>
                <span className={result.metrics.is_executable ? "text-success" : "text-error"}>
                  Executable: <strong>{result.metrics.is_executable ? "Yes" : "No"}</strong>
                </span>
              </div>
            </div>
            <button
              onClick={handleDownload}
              className="secondary-btn"
            >
              Download JSON
            </button>
          </div>

          <div className="panels-grid">
            <OutputPanel title="Intent IR" data={result.intent_ir} />
            <OutputPanel title="Architecture Plan" data={result.architecture_plan} />
            <OutputPanel title="Database Schema" data={result.executable_config.database_schema} />
            <OutputPanel title="API Schema" data={result.executable_config.api_schema} />
            <OutputPanel title="UI Schema" data={result.executable_config.ui_schema} />
            <OutputPanel title="Validation Results" data={result.validation_results} />
          </div>
        </div>
      )}
    </main>
  );
}

function OutputPanel({ title, data }: { title: string; data: any }) {
  const highlightJSON = (jsonObj: any) => {
    if (!jsonObj) return "";
    const jsonStr = JSON.stringify(jsonObj, null, 2);
    // Escape HTML to prevent XSS issues inside dangerouslySetInnerHTML
    const escapedStr = jsonStr.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    
    return escapedStr.replace(/("(\\u[a-zA-Z0-9]{4}|\\[^u]|[^\\"])*"(\s*:)?|\b(true|false|null)\b|-?\d+(?:\.\d*)?(?:[eE][+\-]?\d+)?)/g, function (match) {
      let cls = 'json-number';
      if (/^"/.test(match)) {
        if (/:$/.test(match)) {
          cls = 'json-key';
        } else {
          cls = 'json-string';
        }
      } else if (/true|false/.test(match)) {
        cls = 'json-boolean';
      } else if (/null/.test(match)) {
        cls = 'json-null';
      }
      return `<span class="${cls}">${match}</span>`;
    });
  };

  return (
    <div className="data-panel">
      <div className="data-panel-header">
        {title}
      </div>
      <div className="data-panel-content">
        <pre dangerouslySetInnerHTML={{ __html: highlightJSON(data) }} />
      </div>
    </div>
  );
}
