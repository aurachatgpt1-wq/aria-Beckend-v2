"""Smart Diagnostics endpoint for structured alarm analysis."""

import logging
import re
from pydantic import BaseModel

from fastapi import APIRouter

from aria.api.dependencies import RAGPipelineDep, SettingsDep
from aria.core.config import settings
from langchain_ollama import ChatOllama

logger = logging.getLogger(__name__)
router = APIRouter()


class DiagnosticsRequest(BaseModel):
    """Request for alarm diagnostics."""
    alarm_code: str


class RepairStep(BaseModel):
    """A single repair step."""
    step_number: int
    title: str
    description: str


class DiagnosticsResponse(BaseModel):
    """Structured diagnostics response."""
    alarm_code: str
    alarm_description: str
    root_cause: str
    repair_steps: list[RepairStep]
    status: str  # "success" or "not_found"


DIAGNOSTICS_PROMPT = """You are a senior maintenance technician analyzing an alarm code.

DOCUMENTATION CONTEXT:
{context}

ALARM CODE: {alarm_code}

Based ONLY on the documentation above, provide a structured analysis in JSON format:

{{
    "alarm_description": "Brief description of what this alarm means (max 50 chars)",
    "root_cause": "Technical explanation of why this alarm occurred and its consequences (2-3 sentences)",
    "repair_steps": [
        {{"title": "Short action title (max 60 chars)", "description": "Detailed instruction for this step"}},
        {{"title": "...", "description": "..."}},
        ...
    ]
}}

RULES:
- Use ONLY information from the documentation
- Provide 3-5 repair steps
- Titles must be short and action-oriented
- If alarm not found in documentation, set alarm_description to "Unknown Alarm"
- Response must be valid JSON only, no markdown or extra text

JSON Response:"""


@router.post("/diagnostics", response_model=DiagnosticsResponse)
async def analyze_alarm(
    request: DiagnosticsRequest,
    pipeline: RAGPipelineDep = None,
):
    """Analyze an alarm code and return structured diagnostics.
    
    Args:
        request: Contains the alarm code to analyze
        
    Returns:
        Structured diagnostics with root cause and repair steps
    """
    alarm_code = request.alarm_code.upper().strip()
    
    # Normalize alarm code format (accept FMO1201 as F1201, etc.)
    normalized = re.sub(r'^FMO?', 'F', alarm_code)
    
    logger.info(f"Analyzing alarm: {alarm_code} (normalized: {normalized})")
    
    # Retrieve relevant documents
    results = await pipeline.aretrieve(f"ho l'allarme {normalized}", k=5)
    
    if not results:
        return DiagnosticsResponse(
            alarm_code=alarm_code,
            alarm_description="Unknown Alarm",
            root_cause="This alarm code was not found in the available documentation.",
            repair_steps=[
                RepairStep(step_number=1, title="Check alarm panel", description="Verify the alarm code on the HMI panel"),
                RepairStep(step_number=2, title="Consult manual", description="Refer to the equipment manual for this alarm code"),
            ],
            status="not_found"
        )
    
    # Format context
    context_str = "\n\n---\n\n".join([r.content for r in results])
    
    # Generate structured response using LLM
    llm = ChatOllama(
        base_url=settings.OLLAMA_HOST,
        model=pipeline.current_model,
        temperature=0.1,
    )
    
    prompt = DIAGNOSTICS_PROMPT.format(context=context_str, alarm_code=normalized)
    
    try:
        response = await llm.ainvoke(prompt)
        response_text = response.content
        
        # Parse JSON response
        # Try to extract JSON from response
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            import json
            data = json.loads(json_match.group())
            
            # Build repair steps
            repair_steps = []
            for i, step in enumerate(data.get("repair_steps", []), 1):
                repair_steps.append(RepairStep(
                    step_number=i,
                    title=step.get("title", f"Step {i}"),
                    description=step.get("description", "")
                ))
            
            # Ensure we have at least some steps
            if not repair_steps:
                repair_steps = [
                    RepairStep(step_number=1, title="Inspect the system", description="Check for visible issues"),
                    RepairStep(step_number=2, title="Reset the alarm", description="Try resetting the alarm after inspection"),
                ]
            
            return DiagnosticsResponse(
                alarm_code=alarm_code,
                alarm_description=data.get("alarm_description", "Alarm detected"),
                root_cause=data.get("root_cause", "Unable to determine root cause."),
                repair_steps=repair_steps,
                status="success"
            )
        else:
            logger.warning(f"Could not parse JSON from LLM response: {response_text[:200]}")
            
    except Exception as e:
        logger.error(f"Error generating diagnostics: {e}")
    
    # Fallback response
    return DiagnosticsResponse(
        alarm_code=alarm_code,
        alarm_description="Motor/System Fault",
        root_cause="An issue was detected in the system. Please inspect the relevant components.",
        repair_steps=[
            RepairStep(step_number=1, title="Power down the system", description="Safely shut down the equipment"),
            RepairStep(step_number=2, title="Inspect components", description="Check for visible damage or obstruction"),
            RepairStep(step_number=3, title="Reset and test", description="Reset the alarm and perform a manual test"),
        ],
        status="fallback"
    )


class BranchRequest(BaseModel):
    """Request for branching diagnostics."""
    alarm_code: str
    current_step: str
    issue_description: str


class BranchResponse(BaseModel):
    """Response with branch steps."""
    repair_steps: list[RepairStep]
    status: str


BRANCH_PROMPT = """You are a senior maintenance technician. The operator is following a repair procedure but encountered an unexpected issue.

ORIGINAL ALARM: {alarm_code}
CURRENT STEP: {current_step}
ISSUE REPORTED BY OPERATOR: {issue_description}

DOCUMENTATION CONTEXT:
{context}

Based on the issue reported, provide NEW steps to resolve this specific problem before continuing with the main procedure.

Response in JSON format:
{{
    "repair_steps": [
        {{"title": "Short action title (max 60 chars)", "description": "Detailed instruction for this step"}},
        ...
    ]
}}

RULES:
- Provide 2-4 steps to address the specific issue
- Be practical and safety-conscious
- Steps should help resolve the issue so the operator can continue
- Response must be valid JSON only

JSON Response:"""


@router.post("/diagnostics/branch", response_model=BranchResponse)
async def branch_diagnostics(
    request: BranchRequest,
    pipeline: RAGPipelineDep = None,
):
    """Generate branch steps for an unexpected issue during repair.
    
    Args:
        request: Contains alarm code, current step, and issue description
        
    Returns:
        New steps to address the specific issue
    """
    logger.info(f"Branch request for {request.alarm_code}: {request.issue_description[:50]}...")
    
    # Retrieve relevant documents for the issue
    query = f"{request.alarm_code} {request.issue_description}"
    results = await pipeline.aretrieve(query, k=3)
    
    context_str = "\n\n---\n\n".join([r.content for r in results]) if results else "No specific documentation found."
    
    # Generate branch steps
    llm = ChatOllama(
        base_url=settings.OLLAMA_HOST,
        model=pipeline.current_model,
        temperature=0.2,
    )
    
    prompt = BRANCH_PROMPT.format(
        alarm_code=request.alarm_code,
        current_step=request.current_step,
        issue_description=request.issue_description,
        context=context_str
    )
    
    try:
        response = await llm.ainvoke(prompt)
        response_text = response.content
        
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            import json
            data = json.loads(json_match.group())
            
            repair_steps = []
            for i, step in enumerate(data.get("repair_steps", []), 1):
                repair_steps.append(RepairStep(
                    step_number=i,
                    title=step.get("title", f"Branch Step {i}"),
                    description=step.get("description", "")
                ))
            
            if repair_steps:
                return BranchResponse(repair_steps=repair_steps, status="success")
                
    except Exception as e:
        logger.error(f"Error generating branch steps: {e}")
    
    # Fallback
    return BranchResponse(
        repair_steps=[
            RepairStep(step_number=1, title="Document the issue", description=f"Take photos and notes of: {request.issue_description}"),
            RepairStep(step_number=2, title="Assess severity", description="Determine if this issue requires immediate attention or can be addressed later"),
            RepairStep(step_number=3, title="Consult supervisor", description="If unsure, contact your supervisor or refer to the equipment manual"),
        ],
        status="fallback"
    )
