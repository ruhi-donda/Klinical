import asyncio
from dotenv import load_dotenv
load_dotenv()
from dedalus_labs import AsyncDedalus, DedalusRunner
from clinical_trials_api import search_clinical_trials, get_trial_details



async def match_trials_freeform(user_query: str) -> str:
    """
    Uses Dedalus to:
    - interpret the user's free-text description
    - extract condition, age range, location, constraints
    - query clinical trials API via tools
    - return a JSON object: { "trials": [ ... ] }
    """
    client = AsyncDedalus()
    runner = DedalusRunner(client)

    prompt = f"""
You are Klinical, an assistant that helps users discover suitable clinical trials.

IMPORTANT: You have access to tools that query the real ClinicalTrials.gov database. You MUST call these tools to get actual information. Do NOT make up or hallucinate trial information.

The user will describe their situation in free text. Your job:

1. Carefully read the user's description:
   - Extract condition/disease (e.g., "breast cancer", "diabetes", "hypertension").
   - Infer approximate age or age range if mentioned.
   - Use any location hints (city, state, country).
   - Note treatment history or constraints (e.g., "no prior chemo", "prefer Phase 2").
   - Ignore any explicit names, phone numbers, emails, or IDs if the user includes them by mistake.

2. YOU MUST CALL THE AVAILABLE TOOLS to get real data:
   - FIRST: Call the search_clinical_trials tool with the condition you extracted. Include location if mentioned.
   - If the user mentions a specific phase preference, include that in your search.
   - If the first search returns no results, try a broader search (e.g., remove location filter, try more general condition terms).
   - For each trial found, gather the actual data from the tool responses.
   - If you need more details about a specific trial, you can call get_trial_details with its NCT ID.

3. After you have collected REAL data from the tools, format it into JSON:
   - If you found trials: Return a JSON object with the trials array populated with real data from the tools.
   - If you found NO trials after trying the tools: Return a JSON object with an empty trials array AND include a helpful message explaining that no trials were found and suggesting the user try broader search terms or different locations.
   - Convert everything into clear, neutral, 8th-grade-level language.
   - Do NOT provide medical advice or guarantee coverage.
   - Do NOT include user-identifying details.
   - Return ONLY a valid JSON object of the form:
     {{
       "trials": [
         {{
           "title": "...",
           "location": "...",
           "phase": "...",
           "status": "...",
           "summary": "...",
           "eligibility": "...",
           "cost_info": "Most clinical trials cover the cost of the study drug and related procedures. Travel costs vary by trial. Contact the study team for specific details.",
           "link": "..."
         }},
         ...
       ],
       "message": "..." // Include this only if trials array is empty, with a helpful message
     }}

User description:
\"\"\"{user_query}\"\"\"
"""

    response = await runner.run(
        input=prompt,
        model="openai/gpt-5-mini",
        tools=[search_clinical_trials, get_trial_details],  # Pass Python functions as tools
        max_steps=20  # Allow multiple tool calls
    )

    return response.final_output


