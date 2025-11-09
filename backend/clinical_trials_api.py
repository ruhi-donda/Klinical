import httpx
import asyncio
from typing import Optional, List, Dict, Any
import json
import requests  # Add this import

async def search_clinical_trials(
    condition: str,
    location: Optional[str] = None,
    phase: Optional[str] = None,
    status: Optional[str] = None,
    max_results: int = 10
) -> Dict[str, Any]:
    """
    Search for clinical trials from ClinicalTrials.gov API.
    
    Args:
        condition: The medical condition or disease to search for (e.g., "breast cancer", "diabetes")
        location: Optional location filter (e.g., "New York", "California", "New Jersey")
        phase: Optional trial phase filter (e.g., "Phase 2", "Phase 3")
        status: Optional status filter (e.g., "RECRUITING", "ACTIVE_NOT_RECRUITING")
        max_results: Maximum number of results to return (default: 10, max: 100)
    
    Returns:
        A dictionary containing trial results with fields: nct_id, title, status, phase, locations, conditions, summary, eligibility, link
    """
    base_url = "https://clinicaltrials.gov/api/v2/studies"
    
    # ClinicalTrials.gov API v2 format: use query.cond for condition, query.locn for location
    params = {
        "format": "json",
        "query.cond": condition,
        "pageSize": min(max_results, 100)
    }
    
    if location:
        params["query.locn"] = location
    
    # Filter by status if provided
    if status:
        params["filter.overallStatus"] = status.upper()
    
    # Use requests library (synchronous) but run it in thread pool to keep async
    # This often works better than httpx for APIs that block automated requests
    try:
        # Run synchronous requests in thread pool
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: requests.get(
                base_url,
                params=params,
                headers={
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    "Accept": "application/json",
                    "Accept-Language": "en-US,en;q=0.9",
                    "Referer": "https://clinicaltrials.gov/",
                },
                timeout=30
            )
        )
        
        if response.status_code != 200:
            # Try without location if it failed
            if location:
                params_no_loc = {
                    "format": "json",
                    "query.cond": condition,
                    "pageSize": min(max_results, 100)
                }
                if status:
                    params_no_loc["filter.overallStatus"] = status.upper()
                
                response = await loop.run_in_executor(
                    None,
                    lambda: requests.get(
                        base_url,
                        params=params_no_loc,
                        headers={
                            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                            "Accept": "application/json",
                            "Accept-Language": "en-US,en;q=0.9",
                            "Referer": "https://clinicaltrials.gov/",
                        },
                        timeout=30
                    )
                )
            
            if response.status_code != 200:
                return {
                    "error": f"HTTP {response.status_code}",
                    "trials": [],
                    "message": f"API returned error {response.status_code}. Please try again.",
                    "debug": {
                        "url": response.url,
                        "status": response.status_code,
                        "text": response.text[:200]
                    }
                }
        
        data = response.json()
        studies = data.get("studies", [])
        
        trials = []
        for study in studies[:max_results]:
            try:
                # Handle nested protocolSection structure
                if "protocolSection" in study:
                    protocol = study.get("protocolSection", {})
                else:
                    protocol = study
                
                if not protocol or not isinstance(protocol, dict):
                    continue
                    
                identification = protocol.get("identificationModule", {})
                if not identification:
                    continue
                    
                status_module = protocol.get("statusModule", {})
                design = protocol.get("designModule", {})
                eligibility = protocol.get("eligibilityModule", {})
                description = protocol.get("descriptionModule", {})
                contacts = protocol.get("contactsLocationsModule", {})
                
                # Extract locations
                locations = []
                for loc in contacts.get("locations", []):
                    if not isinstance(loc, dict):
                        continue
                    loc_parts = []
                    if loc.get("facility"):
                        loc_parts.append(str(loc["facility"]))
                    if loc.get("city"):
                        loc_parts.append(str(loc["city"]))
                    if loc.get("state"):
                        loc_parts.append(str(loc["state"]))
                    if loc.get("country"):
                        loc_parts.append(str(loc["country"]))
                    if loc_parts:
                        locations.append(", ".join(loc_parts))
                
                # Get brief summary
                brief_summary = ""
                if description:
                    brief_summary = description.get("briefSummary", "")
                    if not brief_summary:
                        detailed = description.get("detailedDescription", "")
                        if detailed:
                            brief_summary = detailed[:500] + "..." if len(detailed) > 500 else detailed
                
                # Get eligibility criteria
                eligibility_text = ""
                if eligibility:
                    eligibility_text = eligibility.get("eligibilityCriteria", "")
                    if len(eligibility_text) > 500:
                        eligibility_text = eligibility_text[:500] + "..."
                
                nct_id = identification.get("nctId", "")
                if not nct_id:
                    continue
                
                title = identification.get("briefTitle", "") or identification.get("officialTitle", "") or "Clinical Trial"
                
                trial = {
                    "nct_id": nct_id,
                    "title": title,
                    "status": status_module.get("overallStatus", "UNKNOWN") if status_module else "UNKNOWN",
                    "phase": ", ".join(design.get("phases", [])) if design and design.get("phases") else "N/A",
                    "locations": "; ".join(locations) if locations else "Not specified",
                    "conditions": ", ".join(protocol.get("conditionsModule", {}).get("conditions", [])) if protocol.get("conditionsModule") else "",
                    "summary": brief_summary or "No summary available",
                    "eligibility": eligibility_text or "See official listing for eligibility criteria",
                    "link": f"https://clinicaltrials.gov/study/{nct_id}"
                }
                trials.append(trial)
            except Exception:
                continue
        
        if not trials:
            return {
                "trials": [],
                "total_found": 0,
                "message": f"No trials found for condition '{condition}'" + (f" in {location}" if location else "")
            }
        
        return {
            "trials": trials,
            "total_found": len(trials)
        }
        
    except requests.exceptions.RequestException as e:
        return {
            "error": str(e),
            "trials": [],
            "message": f"Error connecting to ClinicalTrials.gov: {str(e)}. Please try again."
        }
    except Exception as e:
        return {
            "error": str(e),
            "trials": [],
            "message": f"Error searching for trials: {str(e)}. Please try again."
        }


async def get_trial_details(nct_id: str) -> Dict[str, Any]:
    """
    Get detailed information about a specific clinical trial by its NCT ID.
    
    Args:
        nct_id: The NCT ID of the trial (e.g., "NCT01234567")
    
    Returns:
        A dictionary containing detailed trial information
    """
    trial_num = nct_id.replace("NCT", "").strip()
    url = f"https://clinicaltrials.gov/api/v2/studies/{trial_num}"
    
    try:
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: requests.get(
                url,
                params={"format": "json"},
                headers={
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    "Accept": "application/json",
                    "Accept-Language": "en-US,en;q=0.9",
                    "Referer": "https://clinicaltrials.gov/",
                },
                timeout=30
            )
        )
        
        if response.status_code != 200:
            return {
                "error": f"HTTP {response.status_code}",
                "nct_id": nct_id,
                "message": f"Could not fetch trial: HTTP {response.status_code}"
            }
        
        data = response.json()
        
        # Handle nested structure
        if "protocolSection" in data:
            study = data.get("protocolSection", {})
        else:
            study = data
        
        identification = study.get("identificationModule", {})
        status_module = study.get("statusModule", {})
        design = study.get("designModule", {})
        eligibility = study.get("eligibilityModule", {})
        description = study.get("descriptionModule", {})
        contacts = study.get("contactsLocationsModule", {})
        
        locations = []
        for loc in contacts.get("locations", []):
            loc_parts = []
            if loc.get("facility"):
                loc_parts.append(str(loc["facility"]))
            if loc.get("city"):
                loc_parts.append(str(loc["city"]))
            if loc.get("state"):
                loc_parts.append(str(loc["state"]))
            if loc.get("country"):
                loc_parts.append(str(loc["country"]))
            if loc_parts:
                locations.append(", ".join(loc_parts))
        
        return {
            "nct_id": identification.get("nctId", ""),
            "title": identification.get("briefTitle", ""),
            "official_title": identification.get("officialTitle", ""),
            "status": status_module.get("overallStatus", ""),
            "phase": ", ".join(design.get("phases", [])) if design and design.get("phases") else "N/A",
            "locations": "; ".join(locations) if locations else "Not specified",
            "conditions": ", ".join(study.get("conditionsModule", {}).get("conditions", [])) if study.get("conditionsModule") else "",
            "summary": description.get("briefSummary", ""),
            "detailed_description": description.get("detailedDescription", ""),
            "eligibility": eligibility.get("eligibilityCriteria", "") if eligibility else "",
            "minimum_age": eligibility.get("minimumAge", "") if eligibility else "",
            "maximum_age": eligibility.get("maximumAge", "") if eligibility else "",
            "gender": eligibility.get("gender", "") if eligibility else "",
            "link": f"https://clinicaltrials.gov/study/{identification.get('nctId', '')}"
        }
    except Exception as e:
        return {
            "error": f"Error: {str(e)}",
            "nct_id": nct_id,
            "message": f"Could not fetch trial details: {str(e)}"
        }
