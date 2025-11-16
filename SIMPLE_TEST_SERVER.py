#!/usr/bin/env python3
"""
Simple Test Server for Nirikshan - Bypasses Authentication Issues
This creates a minimal web interface to test the backend API
"""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import requests
import json

app = FastAPI(title="Nirikshan Simple Test Interface")

# HTML template for the test interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nirikshan - Simple Test Interface</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            color: #2c3e50;
            margin-bottom: 30px;
        }
        .status-card {
            background: #e8f5e8;
            border: 1px solid #4caf50;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .error-card {
            background: #ffe8e8;
            border: 1px solid #f44336;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .test-section {
            margin: 20px 0;
            padding: 20px;
            border: 1px solid #ddd;
            border-radius: 5px;
        }
        button {
            background: #4caf50;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            margin: 5px;
        }
        button:hover {
            background: #45a049;
        }
        .json-output {
            background: #f8f8f8;
            padding: 10px;
            border-radius: 5px;
            font-family: monospace;
            white-space: pre-wrap;
            max-height: 300px;
            overflow-y: auto;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 Nirikshan - Simple Test Interface</h1>
            <p>Enhanced Accident Detection with AI Severity Analysis</p>
        </div>

        <div class="test-section">
            <h3>🔧 Backend API Status</h3>
            <button onclick="testBackend()">Test Backend Connection</button>
            <div id="backend-status"></div>
        </div>

        <div class="test-section">
            <h3>🧠 AI Severity Analysis Test</h3>
            <p>Test the severity analysis with sample data:</p>
            <button onclick="testSeverity()">Test Severity Analysis</button>
            <div id="severity-result"></div>
        </div>

        <div class="test-section">
            <h3>📊 System Information</h3>
            <div class="status-card">
                <strong>✅ Simple Test Server:</strong> Running on http://localhost:9000<br>
                <strong>🔧 Backend API:</strong> http://localhost:8000<br>
                <strong>🌐 Original Frontend:</strong> http://localhost:3000<br>
                <strong>📚 API Documentation:</strong> http://localhost:8000/docs
            </div>
        </div>

        <div class="test-section">
            <h3>🎯 Features Available</h3>
            <ul>
                <li>✅ Real-time accident detection with YOLOv11</li>
                <li>✅ AI-powered severity analysis (MINOR/MAJOR/CRITICAL)</li>
                <li>✅ Enhanced feature extraction (deformation + speed)</li>
                <li>✅ Training system for custom datasets</li>
                <li>✅ WebSocket real-time updates</li>
            </ul>
        </div>
    </div>

    <script>
        async function testBackend() {
            const statusDiv = document.getElementById('backend-status');
            statusDiv.innerHTML = '<p>Testing backend connection...</p>';
            
            try {
                const response = await fetch('http://localhost:8000');
                const data = await response.json();
                
                if (response.ok) {
                    statusDiv.innerHTML = `
                        <div class="status-card">
                            <strong>✅ Backend Status:</strong> ${data.status}<br>
                            <strong>🔧 Service:</strong> ${data.service}<br>
                            <strong>📦 Version:</strong> ${data.version}<br>
                            <strong>💬 Message:</strong> ${data.message}
                        </div>
                    `;
                } else {
                    throw new Error('Backend not responding correctly');
                }
            } catch (error) {
                statusDiv.innerHTML = `
                    <div class="error-card">
                        <strong>❌ Backend Error:</strong> ${error.message}<br>
                        <strong>💡 Solution:</strong> Make sure backend is running on port 8000
                    </div>
                `;
            }
        }

        async function testSeverity() {
            const resultDiv = document.getElementById('severity-result');
            resultDiv.innerHTML = '<p>Testing severity analysis...</p>';
            
            try {
                // Test with sample features [deformation, speed]
                const testData = {
                    features: [25.5, 45.2]  // Sample deformation and speed values
                };
                
                const response = await fetch('http://localhost:8000/predict-severity', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(testData)
                });
                
                if (response.ok) {
                    const result = await response.json();
                    resultDiv.innerHTML = `
                        <div class="status-card">
                            <strong>🎯 Severity Analysis Result:</strong><br>
                            <div class="json-output">${JSON.stringify(result, null, 2)}</div>
                        </div>
                    `;
                } else {
                    throw new Error('Severity analysis endpoint not available');
                }
            } catch (error) {
                resultDiv.innerHTML = `
                    <div class="error-card">
                        <strong>❌ Severity Test Error:</strong> ${error.message}<br>
                        <strong>💡 Note:</strong> This is normal - the endpoint may need to be implemented
                    </div>
                `;
            }
        }

        // Auto-test backend on page load
        window.onload = function() {
            testBackend();
        };
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_TEMPLATE

@app.get("/status")
async def status():
    try:
        # Test backend connection
        backend_response = requests.get("http://localhost:8000", timeout=5)
        backend_status = backend_response.json() if backend_response.status_code == 200 else None
        
        return {
            "simple_server": "running",
            "backend_connection": "connected" if backend_status else "disconnected",
            "backend_status": backend_status,
            "message": "Simple test interface is working!"
        }
    except Exception as e:
        return {
            "simple_server": "running",
            "backend_connection": "disconnected",
            "error": str(e),
            "message": "Simple test interface is working, but backend may be down"
        }

if __name__ == "__main__":
    print("🚀 Starting Nirikshan Simple Test Server...")
    print("📍 Access at: http://localhost:9000")
    print("🔧 Backend should be at: http://localhost:8000")
    print("🌐 Original frontend at: http://localhost:3000")
    uvicorn.run(app, host="0.0.0.0", port=9000)
