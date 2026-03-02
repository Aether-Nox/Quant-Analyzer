import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from pydantic import BaseModel, Field
from typing import List

# Define the exact mathematical output required for the MBB Matrix
class PricingTier(BaseModel):
    tier_name: str = Field(description="Name of the plan (e.g., Pro, Enterprise)")
    price_usd: float = Field(description="Monthly price converted to pure float.")
    feature_count: int = Field(description="Total number of discrete features listed.")

class SaaSMatrix(BaseModel):
    company_name: str = Field(description="The name of the SaaS platform.")
    tiers: List[PricingTier]
    market_gap_hypothesis: str = Field(description="1 sentence identifying what this platform is missing.")

async def extract_competitor_data(raw_scraped_text: str) -> dict:
    """
    Takes the raw, noisy text stripped by Playwright and forces the Gemini 
    model to deterministically extract the quantitative metrics.
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY environment variable is missing.")

    # Using Gemini 1.5 Pro for its massive context window (can read whole websites)
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.0, # Zero temperature for deterministic, factual extraction
        google_api_key=api_key
    )

    prompt = PromptTemplate.from_template(
        """
        You are an elite M&A Technical Consultant. Analyze the following raw scraped website data.
        Extract the pricing tiers, normalize the prices to USD floats, and count the features.
        
        Raw Data:
        {text}
        
        Output valid JSON only matching the schema.
        """
    )

    # In LangChain, we chain the prompt to the model and force it to bind to the Pydantic schema
    chain = prompt | llm.with_structured_output(SaaSMatrix)

    try:
        # Execute the extraction
        result = chain.invoke({"text": raw_scraped_text[:50000]}) # Cap text to save tokens
        return result.model_dump()
    except Exception as e:
        print(f"[LLM ERROR] Matrix extraction failed: {e}")
        return {"error": "Failed to parse competitor data."}