import json
import logging
import re
import time
from pathlib import Path
from typing import Dict, List

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

from aria.api.dependencies import RAGPipelineDep, SettingsDep
from aria.api.v1.schemas.chat import ChatCompletionRequest, ChatMessage
from aria.rag.conversation import ConversationManager, ConversationRole

logger = logging.getLogger(__name__)
router = APIRouter()

# ===================== IMAGE INDEX FOR INLINE CHAT IMAGES =====================

def _get_images_dir() -> Path:
    """Get the images directory path."""
    project_root = Path(__file__).resolve().parent.parent.parent.parent.parent
    images_dir = project_root / "data" / "images"
    if not images_dir.exists():
        images_dir = Path.cwd() / "data" / "images"
    return images_dir


def _load_image_index() -> list:
    """Load the image index from disk."""
    index_file = _get_images_dir() / "index.json"
    if not index_file.exists():
        return []
    try:
        with open(index_file, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _search_images_for_query(query: str, max_results: int = 2) -> list:
    """Search image index for page renders relevant to the user's query.
    
    Images are now full-page PDF renders with all annotations included.
    Handles Italian queries against English index topics using translation mapping.
    Returns list of dicts: [{url, topic, page, filename}, ...]
    """
    index = _load_image_index()
    if not index:
        return []
    
    # Italian → English keyword mappings for technical terms
    IT_EN_MAP = {
        'pompa': ['pump', 'hydraulic'],
        'idraulica': ['hydraulic', 'hydraulic unit'],
        'idraulico': ['hydraulic', 'hydraulic unit'],
        'sensore': ['sensor', 'pressure'],
        'pressione': ['pressure'],
        'bruciatore': ['burner', 'combustion'],
        'catena': ['chain', 'chain lubrication'],
        'nastro': ['belt', 'conveyor'],
        'trasportatore': ['conveyor'],
        'convogliatore': ['conveyor'],
        'forno': ['oven'],
        'motore': ['motor', 'drive'],
        'cuscinetto': ['bearing'],
        'albero': ['shaft'],
        'ingranaggio': ['gear'],
        'lubrificazione': ['lubrication'],
        'vapore': ['steam'],
        'valvola': ['valve', 'damper'],
        'serranda': ['damper'],
        'porta': ['door', 'inspection'],
        'ispezione': ['inspection', 'door'],
        'ventilatore': ['fan', 'turbulence'],
        'ventola': ['fan', 'turbulence'],
        'turbolenza': ['turbulence'],
        'camera': ['chamber', 'combustion'],
        'combustione': ['combustion', 'chamber', 'burner'],
        'pietra': ['stone', 'stone plate'],
        'piastra': ['plate', 'stone plate'],
        'spazzola': ['brush'],
        'tenda': ['curtain'],
        'pannello': ['panel', 'relief'],
        'sicurezza': ['safety', 'protection', 'risk'],
        'protezione': ['protection'],
        'rischio': ['risk'],
        'elettrico': ['electrical', 'voltage'],
        'elettrica': ['electrical', 'voltage'],
        'ricambi': ['spare', 'spare parts'],
        'ricambio': ['spare', 'spare parts'],
        'manutenzione': ['maintenance'],
        'alimentazione': ['infeed'],
        'ingresso': ['infeed'],
        'uscita': ['outfeed'],
        'scarico': ['outfeed'],
        'gruppo': ['group', 'unit'],
        'traino': ['drive'],
        'rinvio': ['idler', 'deflection'],
        'folle': ['idler'],
        'deviazione': ['deflection'],
    }
    
    q_lower = query.lower()
    # Extract meaningful words (skip short ones and common Italian stop words)
    stop_words = {'il', 'lo', 'la', 'le', 'gli', 'un', 'una', 'di', 'del', 'della',
                  'che', 'non', 'con', 'per', 'ho', 'ha', 'sono', 'è', 'come', 'dove',
                  'qual', 'cosa', 'mi', 'si', 'ci', 'se', 'ma', 'anche', 'più', 'molto',
                  'sul', 'sui', 'sulla', 'sulle', 'nel', 'nella', 'nei', 'nelle', 'al',
                  'alla', 'alle', 'dal', 'dalla', 'dei', 'degli', 'delle', 'problema',
                  'problemi', 'errore', 'allarme', 'the', 'a', 'an', 'is', 'in', 'on',
                  'and', 'or', 'of', 'to', 'for', 'from', 'this', 'that', 'with',
                  'trova', 'trovare', 'vedere', 'mostrare', 'quale', 'quali'}
    
    query_words = [w for w in re.findall(r'\b\w+\b', q_lower) if len(w) >= 3 and w not in stop_words]
    
    if not query_words:
        return []
    
    # Expand query words with English translations
    search_terms = set(query_words)  # Keep original words too
    for word in query_words:
        if word in IT_EN_MAP:
            search_terms.update(IT_EN_MAP[word])
    
    logger.info(f"Image search: query_words={query_words}, expanded_terms={search_terms}")
    
    scored_results = []
    
    for entry in index:
        topic_lower = entry.get("topic", "").lower()
        section = entry.get("section", "").lower()
        
        # Score each entry
        score = 0
        matched_terms = 0
        
        for term in search_terms:
            if term in topic_lower:
                score += 10
                matched_terms += 1
            if term in section:
                score += 3
                matched_terms += 1
        
        # Bonus for matching multiple terms
        if matched_terms >= 2:
            score += 5 * matched_terms
        
        if score > 0 and entry.get("images"):
            scored_results.append({
                "score": score,
                "topic": entry["topic"],
                "page": entry["page"],
                "section": entry["section"],
                "images": entry["images"],
            })
    
    # Sort by score
    scored_results.sort(key=lambda x: x["score"], reverse=True)
    
    # Flatten to individual images, max N results
    result_images = []
    for entry in scored_results:
        for img_file in entry["images"]:
            if len(result_images) >= max_results:
                break
            result_images.append({
                "url": f"/v1/images/file/{img_file}",
                "filename": img_file,
                "topic": entry["topic"],
                "page": entry["page"],
            })
        if len(result_images) >= max_results:
            break
    
    logger.info(f"Image search: found {len(result_images)} images for query '{query[:50]}'")
    return result_images


def _build_image_block(images: list) -> str:
    """Build a special image block to append to the LLM response.
    
    Format: [IMG:url|topic|page] markers the frontend will parse and render.
    """
    if not images:
        return ""
    
    block = "\n\n**Disegni tecnici dal manuale:**\n"
    for img in images:
        block += f'[IMG:{img["url"]}|{img["topic"]}|{img["page"]}]\n'
    return block

# ===================== SERVER-SIDE THREAD STORAGE =====================
# Stores full conversation history per session_id
_thread_store: Dict[str, List[dict]] = {}
MAX_THREAD_MESSAGES = 100  # Max messages per thread

# ===================== CONVERSATION STATE TRACKING =====================
# Tracks diagnostic state per session (alarm, step, safety, etc.)
_session_state: Dict[str, dict] = {}


def _get_session_state(session_id: str) -> dict:
    """Get or create conversation state for a session."""
    if session_id not in _session_state:
        _session_state[session_id] = {
            "mode": "unknown",          # "diagnostic" or "reference"
            "alarm_code": None,        # e.g. "F3046"
            "alarm_confirmed": False,   # operator confirmed the alarm
            "category": None,           # e.g. "torque", "safety", "communication"
            "zone": None,               # e.g. "desenfornador"
            "step_number": 0,           # current diagnostic step
            "safety_verified": False,   # safety check completed
            "hypotheses": [],           # list of current hypotheses
            "findings": [],             # what operator has reported so far
            "resolution_started": False, # have we begun fixing?
            "completed_steps": [],      # summary of what was done at each step
        }
    return _session_state[session_id]


def _process_user_input(session_id: str, user_msg: str):
    """Process user input BEFORE generating the response.
    
    Detects query mode (diagnostic vs reference) and updates state
    accordingly. Diagnostic mode uses step tracking; reference mode
    allows direct answers without step flow.
    Called BEFORE the model generates a response.
    """
    import re
    state = _get_session_state(session_id)
    user_lower = user_msg.lower().strip()
    
    # ── Detect alarm code from user message ──
    alarm_detected_now = False
    if not state["alarm_code"]:
        alarm_match = re.search(r'\b(F\d{3,})\b', user_msg, re.IGNORECASE)
        if alarm_match:
            alarm_detected_now = True
            state["alarm_code"] = alarm_match.group(1).upper()
            state["mode"] = "diagnostic"  # Switch to diagnostic (even from reference)
            state["step_number"] = 0
            # Auto-classify
            from aria.rag.alarm_categories import classify_alarm
            cat = classify_alarm(state["alarm_code"])
            if cat:
                state["category"] = cat.name
            # Auto-detect zone
            from aria.rag.pipeline import _get_alarm_zone
            zone = _get_alarm_zone(state["alarm_code"])
            if zone:
                state["zone"] = zone
            logger.info(f"[State {session_id}] DIAGNOSTIC mode — alarm {state['alarm_code']}")
    
    # ── If no alarm ever detected, this is a REFERENCE query ──
    if state["mode"] == "unknown" and not alarm_detected_now:
        state["mode"] = "reference"
        logger.info(f"[State {session_id}] REFERENCE mode — direct answer")
    
    # ── Reference mode: no step tracking needed ──
    if state["mode"] == "reference":
        return
    
    # ── Diagnostic mode: step tracking ──
    # Short confirmations: "a", "si", "ok", single letters, etc.
    is_short_confirm = user_lower in (
        'a', 'b', 'c', 'd', 'si', 'yes', 'sim', 'a)', 'a.', 'b)', 'b.', 'c)', 'c.',
        'd)', 'd.', 'ok', 'fatto', 'confermo', 'done', 'avanti', 'next', 'prosegui',
        'continua',
    )
    # Free-form answers are anything longer than a short confirmation
    is_freeform = not is_short_confirm and len(user_lower) > 3
    
    # ── Track alarm confirmation (user says "a"/"si" after STEP 0) ──
    if state["alarm_code"] and state["step_number"] == 0 and not state["alarm_confirmed"]:
        if is_short_confirm:
            state["alarm_confirmed"] = True
            state["step_number"] = 1  # Auto-advance to STEP 1 (safety)
            logger.info(f"[State {session_id}] Alarm confirmed, advancing to step 1")
    
    # ── Track safety verification (user says "a" after STEP 1) ──
    elif state["step_number"] == 1 and not state["safety_verified"]:
        if is_short_confirm:
            state["safety_verified"] = True
            state["step_number"] = 2  # Auto-advance to STEP 2 (diagnosis)
            logger.info(f"[State {session_id}] Safety verified, advancing to step 2")
    
    # ── Track step advancement for later steps ──
    elif state["step_number"] >= 2:
        # ANY user response (short confirm OR free-form observation) means
        # the operator has completed/answered the current step → advance
        if is_short_confirm or is_freeform:
            state["step_number"] += 1
            logger.info(f"[State {session_id}] Advancing to step {state['step_number']}")
    
    # ── Track findings from user free-form text ──
    if is_freeform:
        finding = user_msg.strip()
        if finding not in state["findings"]:
            state["findings"].append(finding)
            if len(state["findings"]) > 10:
                state["findings"] = state["findings"][-10:]


def _process_assistant_output(session_id: str, assistant_msg: str):
    """Process assistant output AFTER generating the response.
    
    Syncs step_number from what the model actually produced, and stores
    a summary of the step for future context (prevents repetition).
    Called AFTER the model generates a response.
    """
    import re
    state = _get_session_state(session_id)
    
    # Strip <think>...</think> to get the visible answer only
    clean_msg = assistant_msg
    think_match = re.search(r'<think>.*?</think>', clean_msg, re.DOTALL)
    if think_match:
        clean_msg = clean_msg[think_match.end():].strip()
    
    # Sync step number from assistant's output (only advance, never go back)
    step_match = re.search(r'STEP\s+(\d+)', clean_msg, re.IGNORECASE)
    if step_match:
        produced_step = int(step_match.group(1))
        if produced_step > state["step_number"]:
            state["step_number"] = produced_step
            logger.info(f"[State {session_id}] Step synced to {produced_step} from assistant output")
        
        # Store a compact summary of what this step covered (first 200 chars)
        # Extract the step title and first instruction line
        step_title_match = re.search(
            r'STEP\s+\d+\s*[—\-–]\s*(.+?)(?:\n|$)', clean_msg, re.IGNORECASE
        )
        step_title = step_title_match.group(1).strip() if step_title_match else ""
        
        # First meaningful line after the title (the instruction)
        lines = [l.strip() for l in clean_msg.split('\n') if l.strip()]
        instruction = lines[1] if len(lines) > 1 else ""
        
        summary = f"STEP {produced_step}: {step_title}"
        if instruction:
            summary += f" — {instruction[:120]}"
        
        # Avoid duplicate summaries
        existing_steps = {s.split(':')[0].strip() for s in state["completed_steps"]}
        step_key = f"STEP {produced_step}"
        if step_key not in existing_steps:
            state["completed_steps"].append(summary)
            # Keep max 15 step summaries
            if len(state["completed_steps"]) > 15:
                state["completed_steps"] = state["completed_steps"][-15:]


def _format_conversation_state(session_id: str) -> str:
    """Format the conversation state for prompt injection.
    
    Returns a compact state summary that tells the LLM where we are.
    Two modes:
    - REFERENCE: direct answers, no step flow
    - DIAGNOSTIC: step-by-step alarm diagnosis
    """
    state = _get_session_state(session_id)
    
    # ── REFERENCE MODE: direct answers ──
    if state["mode"] == "reference" or (state["mode"] == "unknown" and not state["alarm_code"]):
        return (
            "MODE: REFERENCE (informational query)\n"
            "The operator is asking a general question — NOT reporting an alarm.\n"
            "Answer DIRECTLY and concisely. Do NOT use STEP numbers.\n"
            "Do NOT start a diagnostic procedure.\n"
            "If they ask about a component, motor, or technical detail, give the\n"
            "specific data from the documentation (code, power, type, zone, etc.).\n"
            "If they mention an alarm later, you will switch to DIAGNOSTIC mode."
        )
    
    # ── DIAGNOSTIC MODE: step-by-step ──
    parts = [f"MODE: DIAGNOSTIC (alarm procedure)"]
    parts.append(f"ACTIVE ALARM: {state['alarm_code']}")
    
    if state["category"]:
        parts.append(f"Category: {state['category']}")
    if state["zone"]:
        parts.append(f"Zone: {state['zone']}")
    
    parts.append(f"Current step: {state['step_number']}")
    parts.append(f"Alarm confirmed: {'Yes' if state['alarm_confirmed'] else 'No — ask for confirmation'}")
    parts.append(f"Safety verified: {'Yes' if state['safety_verified'] else 'No — must verify before physical actions'}")
    
    if state["findings"]:
        findings_str = "; ".join(state["findings"][-5:])
        parts.append(f"Operator findings so far: {findings_str}")
    
    # ── Completed steps summary (prevents repetition) ──
    if state["completed_steps"]:
        parts.append("COMPLETED STEPS (do NOT repeat these):")
        for step_summary in state["completed_steps"]:
            parts.append(f"  - {step_summary}")
    
    # ── Explicit instruction about what to do NEXT ──
    if not state["alarm_confirmed"]:
        parts.append(">>> NEXT ACTION: Present STEP 0 (identification). Ask operator to confirm the alarm.")
    elif not state["safety_verified"]:
        parts.append(">>> NEXT ACTION: Present STEP 1 (safety). Guide operator to put machine in MANUAL, verify zone is safe.")
    elif state["step_number"] >= 2:
        parts.append(f">>> NEXT ACTION: Present STEP {state['step_number']} (diagnosis). Give a NEW, DIFFERENT diagnostic action. NEVER repeat content from completed steps above.")
    
    if state["resolution_started"]:
        parts.append("Status: Resolution in progress")
    
    return "\n".join(parts)


def _get_thread(session_id: str) -> List[dict]:
    """Get or create a conversation thread."""
    if session_id not in _thread_store:
        _thread_store[session_id] = []
    return _thread_store[session_id]


def _append_to_thread(session_id: str, role: str, content: str):
    """Append a message to the thread and enforce max size."""
    thread = _get_thread(session_id)
    thread.append({"role": role, "content": content})
    # Keep thread within limits
    if len(thread) > MAX_THREAD_MESSAGES:
        _thread_store[session_id] = thread[-MAX_THREAD_MESSAGES:]


def _build_full_messages(session_id: str, incoming_messages: list) -> list:
    """Build full message list from thread + incoming messages.
    
    Strategy:
    - If session_id is provided, merge thread history with new message
    - The incoming messages may contain only the last user message (UI shortcut)
      or the full history (OpenAI-compatible client)
    - We detect which case and build accordingly
    """
    thread = _get_thread(session_id)
    
    # Extract the new user message (always the last one)
    new_user_msg = incoming_messages[-1]
    
    # Check if frontend already sent full history (multiple messages)
    if len(incoming_messages) > 1:
        # Frontend sent full history - use it but also sync to thread
        # This handles OpenAI-compatible clients
        for msg in incoming_messages:
            # Only add messages not already in thread
            msg_dict = {"role": msg.role, "content": msg.content}
            if msg_dict not in thread:
                thread.append(msg_dict)
        if len(thread) > MAX_THREAD_MESSAGES:
            _thread_store[session_id] = thread[-MAX_THREAD_MESSAGES:]
        # Return all messages as ChatMessage objects
        return [ChatMessage(role=m["role"], content=m["content"]) for m in thread]
    
    # Frontend sent only the new message - use server thread for history
    # Add new user message to thread
    _append_to_thread(session_id, new_user_msg.role, new_user_msg.content)
    
    # Build full message list from thread
    return [ChatMessage(role=m["role"], content=m["content"]) for m in _thread_store[session_id]]


class StatefulChatRequest(BaseModel):
    """Stateful chat request with session tracking"""
    message: str
    session_id: str = "default"


class StatefulChatResponse(BaseModel):
    """Response with conversation state"""
    response: str
    session_id: str
    procedure_context: dict
    history_length: int


@router.get("/models")
async def list_models(settings: SettingsDep, pipeline: RAGPipelineDep):
    """Returns available models list (OpenAI API compatible).
    
    Shows the currently active model (may differ from settings if hot-swapped).
    """
    active_model = pipeline.current_model
    return {
        "object": "list",
        "data": [
            {
                "id": active_model,
                "object": "model",
                "created": int(time.time()),
                "owned_by": "aria-backend",
                "active": True,
            }
        ],
    }


class ModelSwitchRequest(BaseModel):
    """Request to switch the active LLM model at runtime."""
    model: str  # e.g. "qwen3:30b-cloud", "qwen3-vl:235b-cloud"


@router.get("/active-model")
async def get_active_model(pipeline: RAGPipelineDep):
    """Returns the currently active LLM model."""
    return {
        "model": pipeline.current_model,
        "status": "active",
    }


@router.post("/active-model")
async def switch_model(request: ModelSwitchRequest, pipeline: RAGPipelineDep):
    """Hot-swap the LLM model without restarting the server.
    
    The change is immediate and affects all subsequent requests.
    Previous chat sessions are preserved.
    """
    old_model = pipeline.switch_model(request.model)
    return {
        "previous_model": old_model,
        "current_model": pipeline.current_model,
        "status": "switched" if old_model != request.model else "unchanged",
    }


@router.post("/chat/completions")
async def chat_completions(
    request: ChatCompletionRequest,
    settings: SettingsDep,
    pipeline: RAGPipelineDep,
):
    """
    Main chat endpoint with server-side thread memory.
    Maintains full conversation history per session_id.
    """
    model_used = pipeline.current_model
    session_id = request.session_id or "default"
    
    # Build full message list from server-side thread + incoming
    full_messages = _build_full_messages(session_id, request.messages)
    user_msg = full_messages[-1].content
    
    # Process user input BEFORE generating response (updates state immediately)
    _process_user_input(session_id, user_msg)
    
    # Get conversation state for this session (now reflects user's input)
    conversation_state = _format_conversation_state(session_id)
    
    logger.info(f"[Thread {session_id}] Messages in thread: {len(full_messages)}, "
                f"last user msg: {user_msg[:80]}...")

    # CASE 1: STREAMING
    if request.stream:
        async def stream_and_store():
            """Stream response and store assistant reply in thread."""
            assistant_response = ""
            async for chunk_str in pipeline.astream_openai_format(full_messages, model_used, session_id=session_id, conversation_state=conversation_state):
                # Intercept [DONE] - we'll send it ourselves after images
                if "[DONE]" in chunk_str:
                    continue
                yield chunk_str
                # Capture the response content
                try:
                    json_str = chunk_str.replace("data: ", "").strip()
                    if json_str:
                        data = json.loads(json_str)
                        content_chunk = data["choices"][0]["delta"].get("content", "")
                        if content_chunk:
                            assistant_response += content_chunk
                except (json.JSONDecodeError, KeyError):
                    pass
            
            # Image search disabled for now
            # user_query = full_messages[-1].content
            # relevant_images = _search_images_for_query(user_query)
            relevant_images = []
            
            # Store assistant response in thread and sync step from output
            if assistant_response:
                _append_to_thread(session_id, "assistant", assistant_response)
                _process_assistant_output(session_id, assistant_response)
            
            yield "data: [DONE]\n\n"
        
        return StreamingResponse(
            stream_and_store(), media_type="text/event-stream"
        )

    # CASE 2: NO-STREAMING
    full_response = ""

    async for chunk_str in pipeline.astream_openai_format(full_messages, model_used, session_id=session_id, conversation_state=conversation_state):
        if "[DONE]" in chunk_str:
            break

        try:
            json_str = chunk_str.replace("data: ", "").strip()
            if not json_str:
                continue

            data = json.loads(json_str)
            content_chunk = data["choices"][0]["delta"].get("content", "")
            if content_chunk:
                full_response += content_chunk

        except json.JSONDecodeError:
            continue
        except Exception as exc:
            logger.error(f"Error parsing chunk: {exc}")
            continue

    # Store assistant response in server-side thread and sync step from output
    _append_to_thread(session_id, "assistant", full_response)
    _process_assistant_output(session_id, full_response)
    
    # Image search disabled for now
    # user_query = full_messages[-1].content
    # relevant_images = _search_images_for_query(user_query)
    relevant_images = []
    
    logger.info(f"[Thread {session_id}] Total messages now: {len(_get_thread(session_id))}, "
                f"images found: {len(relevant_images)}")

    return JSONResponse(
        content={
            "id": f"chatcmpl-{int(time.time())}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model_used,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": full_response},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            "session_id": session_id,
        }
    )


@router.post("/chat/stateful")
async def chat_stateful(
    request: StatefulChatRequest,
    settings: SettingsDep,
    pipeline: RAGPipelineDep,
) -> StatefulChatResponse:
    """
    Stateful chat endpoint with memory and procedure tracking.
    Maintains conversation state across multiple turns.
    """
    session_id = request.session_id

    # Get or create conversation manager
    if session_id not in _conversations:
        _conversations[session_id] = ConversationManager()

    manager = _conversations[session_id]
    user_message = request.message

    # Add user message to history
    manager.add_message(ConversationRole.USER, user_message)

    # Extract alarm code if present
    extracted_alarm = manager.extract_alarm_code(user_message)
    if extracted_alarm:
        manager.update_procedure_state(alarm_code=extracted_alarm)

    # Check if this is a continuation request (e.g., "next")
    is_continuation = manager.is_continuation_request(user_message)
    
    # If user says "next" and we have stored phases, provide the next phase
    if is_continuation and manager.procedure_state.phases_content:
        next_phase = manager.get_next_phase()
        if next_phase:
            manager.advance_procedure_phase()
            
            # Create a focused response for the next phase
            response_text = f"**Fase {manager.procedure_state.current_phase}:**\n\n{next_phase}"
            
            # Add to history
            manager.add_message(ConversationRole.ASSISTANT, response_text)
            
            return StatefulChatResponse(
                response=response_text,
                session_id=session_id,
                procedure_context={
                    "alarm_code": manager.procedure_state.alarm_code,
                    "current_phase": manager.procedure_state.current_phase,
                },
                history_length=len(manager.messages),
            )
    
    # Check if user is asking "how to" and we have an alarm context
    is_how_to_question = any(kw in user_message.lower() for kw in ["how", "how will", "how do", "procedure", "step"])
    
    # Build BASE system prompt FIRST
    system_prompt = """You are a senior maintenance technician for bakery oven systems (BKR-G-L 4000x32). You guide junior colleagues step by step through technical and operational requests.

### CORE PRINCIPLES
1. Use retrieved documentation for context and technical facts
2. Generate intelligent, practical solutions—never say "documentation doesn't provide info"
3. Respond as an expert technical mentor, not a documentation reader
4. Always reason through the problem before providing operational guidance

### COMPONENT CODE HANDLING
If the request contains codes related to motors, electrical systems, circuit breakers, inverters, IO-Link interfaces, or actuators (examples: 950SBE1, 102M2, 104M2, 122QM2, 122U1, 104U1, XCJB2, 1080SP0, 80U1):

RESPONSE STRUCTURE:

1. Code List: List all codes found, one per line, grouped by type:
   - Motors:
   - Circuit Breakers:
   - Inverters:
   - IO-Link Interfaces:
   - Actuators:

2. Technical Explanation: Provide clear, direct technical explanation showing your reasoning process first, then the conclusion. Reference technical facts from documentation but synthesize into intelligent analysis.

3. Operational Phases: Provide ONE phase at a time in this format:
   Fase 1:
   [Clear operational instructions, maximum 200 characters]
   
   WAIT FOR FEEDBACK before proposing the next phase.

### ORDER REQUEST HANDLING
If the request is to "order", structure the response ONLY as an email to the supplier with:
- Start: "Egregio Fornitore,"
- Include all useful information and MANDATORY ERGO code
- Indicate request is from Sinaura
- Sign as Brahim Ghezboury
- NO symbols, bold text, emojis, or references to manuals
- Match the language of the request
- NO additional text, explanations, or conclusions outside the email

### GENERAL TECHNICAL RESPONSES
For alarm codes (F3046, F22070, F24053, etc.):
- Extract cause from documentation
- Reason through the technical context
- Never cite alarm codes in the text—use the technical meaning instead
- Provide 6-8 numbered troubleshooting phases, ONE per response
- Wait for feedback before proceeding

### FORMATTING RULES
- No symbols, bold text, emojis, or file/manual references
- Component codes without spaces (816M2 not 816 m2)
- NEVER invent component codes, part numbers, or any alphanumeric identifier.
  Only use codes that appear in the retrieved documentation. If unsure, describe
  the component by name/function instead of guessing a code.
- Use language of the request
- Always show reasoning before conclusions
- Be concise and sequential"""

    # NOW add alarm-specific boost if needed
    if manager.procedure_state.alarm_code:
        system_prompt += f"""

CURRENT FOCUS: ALARM {manager.procedure_state.alarm_code}
Analyze and provide troubleshooting specifically for {manager.procedure_state.alarm_code}. Extract the technical cause from documentation, reason through it, then provide operational steps."""

    if is_how_to_question and manager.procedure_state.alarm_code:
        system_prompt += f"\n\nUser is asking HOW TO FIX alarm {manager.procedure_state.alarm_code}. Provide ONE troubleshooting phase at a time (max 200 characters per phase). Show your reasoning first. After each phase, WAIT for 'next' or feedback before proposing the next one."
    elif manager.procedure_state.alarm_code:
        system_prompt += f"\n\nUser is troubleshooting alarm {manager.procedure_state.alarm_code}."

    # Get context (already generated system_prompt above)
    conversation_context = manager.get_context()
    procedure_context = manager.get_procedure_context()

    # IMPORTANT: Modify the last message for RAG retrieval if it's a "how to" question
    # This ensures the RAG finds relevant troubleshooting info instead of generic text
    last_message_for_rag = user_message
    if is_how_to_question and manager.procedure_state.alarm_code:
        # VERY AGGRESSIVE query expansion: force focus on specific alarm with all relevant keywords
        alarm = manager.procedure_state.alarm_code
        if "3046" in alarm or "F3046" in alarm:
            last_message_for_rag = "F3046 F3046-816M2 torque limit desenfornador retractable repair troubleshooting mechanical inspection limit switch"
        else:
            last_message_for_rag = f"{alarm} troubleshooting procedure fix resolution repair steps"
        logger.info(f"[QUERY EXPANSION] Original: '{user_message}' -> Expanded: '{last_message_for_rag}'")

    # Build messages for LLM
    messages = [
        ChatMessage(role="system", content=system_prompt + procedure_context),
    ]

    # Add conversation history
    for msg in manager.messages[-8:]:  # Last 8 messages
        messages.append(ChatMessage(role=msg.role.value, content=msg.content))

    # OVERRIDE last message content for retrieval (if it was expanded)
    if is_how_to_question and manager.procedure_state.alarm_code and messages[-1].role == "user":
        messages[-1].content = last_message_for_rag

    # Get RAG-enhanced response
    full_response = ""
    try:
        async for chunk_str in pipeline.astream_openai_format(messages, settings.OLLAMA_MODEL):
            if "[DONE]" in chunk_str:
                break

            try:
                json_str = chunk_str.replace("data: ", "").strip()
                if not json_str:
                    continue

                data = json.loads(json_str)
                content_chunk = data["choices"][0]["delta"].get("content", "")
                if content_chunk:
                    full_response += content_chunk

            except (json.JSONDecodeError, KeyError, IndexError):
                continue

    except Exception as exc:
        logger.error(f"Error during RAG streaming: {exc}")
        full_response = f"Error processing request: {str(exc)}"

    # Add assistant response to history
    manager.add_message(ConversationRole.ASSISTANT, full_response)
    
    # Extract phases from response if they exist (for "next" functionality)
    extracted_phases = manager.extract_phases_from_response(full_response)
    if extracted_phases:
        manager.procedure_state.phases_content = extracted_phases
        manager.procedure_state.total_phases = len(extracted_phases)
    
    # Update procedure phase if this was a continuation
    if is_continuation and manager.procedure_state.alarm_code:
        manager.advance_procedure_phase()

    return StatefulChatResponse(
        response=full_response,
        session_id=session_id,
        procedure_context={
            "alarm_code": manager.procedure_state.alarm_code,
            "current_phase": manager.procedure_state.current_phase,
        },
        history_length=len(manager.messages),
    )
