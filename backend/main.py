"""
Fact-Check Agent Backend
========================
FastAPI server that:
1. Accepts PDF uploads
2. Extracts text via pdfplumber
3. Uses Gemini AI to identify factual claims
4. Verifies each claim via Tavily web search
5. Returns structured results with verdicts
"""

import os
import json
import asyncio
import tempfile
import httpx
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import pdfplumber
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# ─── Configuration ────────────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# ─── FastAPI App ──────────────────────────────────────────────────────
app = FastAPI(
    title="FactCheck Agent API",
    description="Upload a PDF, extract claims, verify them against the web.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ═════════════════════════════════════════════════════════════════════
#  STEP 1 — PDF Text Extraction
# ═════════════════════════════════════════════════════════════════════
def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract all text from a PDF file using pdfplumber."""
    full_text = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                full_text.append(text)
    return "\n\n".join(full_text)


# ═════════════════════════════════════════════════════════════════════
#  STEP 2 — Claim Extraction using Gemini
# ═════════════════════════════════════════════════════════════════════
async def extract_claims(text: str) -> list[dict]:
    """Use Gemini to identify specific, verifiable factual claims."""
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY not configured")

    model = genai.GenerativeModel("gemini-1.5-flash")

    prompt = f"""You are a fact-checking analyst. Analyze the following document text and extract ALL specific, verifiable factual claims.

Focus on:
- Statistical claims (numbers, percentages, growth rates)
- Date-specific claims (events, launches, milestones)
- Financial figures (revenue, funding, market size)
- Technical specifications or performance metrics
- Comparative claims (rankings, market position)
- Named entity claims (company facts, person attributions)

For each claim, provide:
1. "claim" — the exact claim statement as found in the text
2. "category" — one of: "statistical", "financial", "date", "technical", "comparative", "attribution"
3. "context" — surrounding context that helps verify the claim (1 sentence)

Return ONLY a valid JSON array. No markdown, no code fences, no explanation.
Example format:
[
  {{
    "claim": "Apple's revenue reached $394 billion in 2022",
    "category": "financial",
    "context": "Discussion about Apple's annual performance"
  }}
]

If no verifiable claims are found, return an empty array: []

DOCUMENT TEXT:
\"\"\"
{text[:12000]}
\"\"\"
"""

    try:
        response = await asyncio.to_thread(
            model.generate_content,
            prompt,
            generation_config=genai.GenerationConfig(
                temperature=0.1,
                max_output_tokens=4096,
            ),
        )

        raw = response.text.strip()
        # Clean markdown fences if present
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1] if "\n" in raw else raw[3:]
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()
        if raw.startswith("json"):
            raw = raw[4:].strip()

        claims = json.loads(raw)
        if not isinstance(claims, list):
            claims = []
        return claims

    except json.JSONDecodeError:
        return [{"claim": "Could not parse claims from document", "category": "error", "context": "Parsing failed"}]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini extraction failed: {str(e)}")


# ═════════════════════════════════════════════════════════════════════
#  STEP 3 — Web Verification using Tavily Search API
# ═════════════════════════════════════════════════════════════════════
async def verify_claim(claim_text: str, client: httpx.AsyncClient) -> dict:
    """Verify a single claim against live web data using Tavily Search API."""
    if not TAVILY_API_KEY:
        return {
            "verdict": "Unverified",
            "confidence": 0,
            "sources": [],
            "explanation": "TAVILY_API_KEY not configured — skipping web verification.",
        }

    try:
        response = await client.post(
            "https://api.tavily.com/search",
            json={
                "api_key": TAVILY_API_KEY,
                "query": f"Is this claim accurate? {claim_text}",
                "search_depth": "advanced",
                "include_answer": True,
                "max_results": 5,
            },
            timeout=30.0,
        )
        response.raise_for_status()
        data = response.json()

        answer = data.get("answer", "")
        results = data.get("results", [])

        sources = [
            {"title": r.get("title", ""), "url": r.get("url", ""), "snippet": r.get("content", "")[:200]}
            for r in results[:3]
        ]

        # Use Gemini to analyze the search results and determine verdict
        verdict_result = await analyze_verdict(claim_text, answer, sources)
        verdict_result["sources"] = sources
        return verdict_result

    except httpx.TimeoutException:
        return {
            "verdict": "Unverified",
            "confidence": 0,
            "sources": [],
            "explanation": "Web search timed out.",
        }
    except Exception as e:
        return {
            "verdict": "Unverified",
            "confidence": 0,
            "sources": [],
            "explanation": f"Verification error: {str(e)}",
        }


async def analyze_verdict(claim: str, search_answer: str, sources: list) -> dict:
    """Use Gemini to analyze search results and determine if a claim is verified."""
    if not GEMINI_API_KEY:
        return {
            "verdict": "Unverified",
            "confidence": 0,
            "explanation": "Cannot analyze without Gemini API key.",
        }

    model = genai.GenerativeModel("gemini-1.5-flash")

    source_text = "\n".join(
        [f"- {s['title']}: {s['snippet']}" for s in sources if s.get("snippet")]
    )

    prompt = f"""You are a fact-checking judge. Based on the web search results below, determine the accuracy of this claim.

CLAIM: "{claim}"

SEARCH ANSWER: {search_answer}

SOURCE SNIPPETS:
{source_text}

Respond with ONLY a valid JSON object (no markdown, no fences):
{{
  "verdict": "Verified" | "Inaccurate" | "False",
  "confidence": <integer 0-100>,
  "explanation": "<1-2 sentence explanation of your verdict>"
}}

Rules:
- "Verified" = claim matches web evidence closely
- "Inaccurate" = claim is partially wrong or uses outdated data
- "False" = claim contradicts web evidence or no supporting evidence found
- If unsure, lean toward "Inaccurate" with lower confidence
"""

    try:
        response = await asyncio.to_thread(
            model.generate_content,
            prompt,
            generation_config=genai.GenerationConfig(temperature=0.1, max_output_tokens=512),
        )

        raw = response.text.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1] if "\n" in raw else raw[3:]
        if raw.endswith("```"):
            raw = raw[:-3]
        raw = raw.strip()
        if raw.startswith("json"):
            raw = raw[4:].strip()

        result = json.loads(raw)
        return {
            "verdict": result.get("verdict", "Unverified"),
            "confidence": result.get("confidence", 50),
            "explanation": result.get("explanation", ""),
        }
    except Exception:
        return {
            "verdict": "Unverified",
            "confidence": 30,
            "explanation": "Could not determine verdict from search results.",
        }


# ═════════════════════════════════════════════════════════════════════
#  API ENDPOINTS
# ═════════════════════════════════════════════════════════════════════
@app.get("/health")
@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "gemini_configured": bool(GEMINI_API_KEY),
        "tavily_configured": bool(TAVILY_API_KEY),
    }


@app.post("/fact-check")
@app.post("/api/fact-check")
async def fact_check(file: UploadFile = File(...)):
    """Main endpoint: upload PDF -> extract claims -> verify each -> return results."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        # Step 1: Extract text
        text = extract_text_from_pdf(tmp_path)
        if not text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from PDF. The file may be scanned/image-based.")

        # Step 2: Extract claims using Gemini
        claims = await extract_claims(text)

        if not claims:
            return JSONResponse(content={
                "filename": file.filename,
                "total_claims": 0,
                "results": [],
                "summary": {"verified": 0, "inaccurate": 0, "false": 0, "unverified": 0},
            })

        # Step 3: Verify each claim against the web
        async with httpx.AsyncClient() as client:
            verification_tasks = []
            for claim_obj in claims:
                claim_text = claim_obj.get("claim", "")
                if claim_text and claim_obj.get("category") != "error":
                    verification_tasks.append(verify_claim(claim_text, client))

            verifications = await asyncio.gather(*verification_tasks, return_exceptions=True)

        # Combine claims with verification results
        results = []
        v_idx = 0
        for claim_obj in claims:
            if claim_obj.get("category") == "error":
                results.append({**claim_obj, "verdict": "Error", "confidence": 0, "sources": [], "explanation": claim_obj.get("context", "")})
                continue

            if v_idx < len(verifications):
                v = verifications[v_idx]
                if isinstance(v, Exception):
                    v = {"verdict": "Unverified", "confidence": 0, "sources": [], "explanation": str(v)}
                v_idx += 1
            else:
                v = {"verdict": "Unverified", "confidence": 0, "sources": [], "explanation": "No verification performed."}

            results.append({
                "claim": claim_obj.get("claim", ""),
                "category": claim_obj.get("category", "unknown"),
                "context": claim_obj.get("context", ""),
                "verdict": v.get("verdict", "Unverified"),
                "confidence": v.get("confidence", 0),
                "sources": v.get("sources", []),
                "explanation": v.get("explanation", ""),
            })

        # Build summary
        summary = {"verified": 0, "inaccurate": 0, "false": 0, "unverified": 0}
        for r in results:
            verdict = r.get("verdict", "").lower()
            if verdict == "verified":
                summary["verified"] += 1
            elif verdict == "inaccurate":
                summary["inaccurate"] += 1
            elif verdict == "false":
                summary["false"] += 1
            else:
                summary["unverified"] += 1

        return JSONResponse(content={
            "filename": file.filename,
            "total_claims": len(results),
            "results": results,
            "summary": summary,
        })

    finally:
        os.unlink(tmp_path)


# ─── Run with: uvicorn main:app --reload --port 8000 ─────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
