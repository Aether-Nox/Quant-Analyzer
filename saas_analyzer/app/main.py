from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from scraper import stealth_scrape
# from llm_engine import extract_competitor_data  # (The Langchain code provided in previous steps)

app = FastAPI(title="SaaS MBB Analyzer API")

# Allow the Next.js frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    target_url: str

@app.post("/api/analyze")
async def analyze_saas_competitor(req: AnalyzeRequest):
    print(f"Received request to analyze: {req.target_url}")
    
    # 1. Trigger the Playwright headless browser
    raw_text = await stealth_scrape(req.target_url)
    
    if not raw_text:
        raise HTTPException(status_code=500, detail="Failed to bypass anti-bot protection.")
        
    # 2. Pass the cleaned text to the Gemini LLM for JSON extraction
    # structured_data = await extract_competitor_data(raw_text)
    
    # 3. Return the calculated MBB metrics back to Next.js
    return {
        "status": "success",
        "url_analyzed": req.target_url,
        "raw_text_length": len(raw_text),
        "data": "LLM Extracted Data Will Appear Here" # Replace with structured_data
    }