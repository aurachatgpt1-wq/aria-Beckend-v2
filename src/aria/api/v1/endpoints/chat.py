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

# ===================== CONVERSATION MANAGERS =====================
# (Removed: /chat/stateful endpoint unified into /chat/completions)

# ===================== DRIVE LOOKUP =====================
# Motor TAG → (drive TAG, drive type, fault format, brake info)
_DRIVE_LOOKUP = {
    # VFD Siemens G120C — fault codes Fxxxx (4 digits)
    "100M2": ("100U1", "Siemens G120C", "Fxxxx (4 cifre, es. F0001)", None),
    "102M2": ("102U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    "104M2": ("104U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    "106M2": ("106U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    "108M2": ("108U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    "110M2": ("110U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    "112M2": ("112U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    "114M2": ("114U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    "116M2": ("116U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    "118M2": ("118U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    "120M2": ("120U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    "122M2": ("122U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    "124M2": ("124U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    "126M2": ("126U1", "Siemens G120C", "Fxxxx (4 cifre)", None),
    # Servo SEW MOVI-C MCX91A — fault codes Fxx (2 digits)
    "764M2": ("764U2", "SEW MCX91A", "Fxx (2 cifre, es. F01)", None),
    "766M2": ("766U2", "SEW MCX91A", "Fxx (2 cifre)", None),
    "768M2": ("768U2", "SEW MCX91A", "Fxx (2 cifre)", None),
    "770M2": ("770U2", "SEW MCX91A", "Fxx (2 cifre)", "BZ1 12Nm"),
    "772M2": ("772U2", "SEW MCX91A", "Fxx (2 cifre)", None),
    "774M2": ("774U2", "SEW MCX91A", "Fxx (2 cifre)", "BZ1 17Nm"),
    "814M2": ("814U2", "SEW MCX91A", "Fxx (2 cifre)", None),
    "816M2": ("816U2", "SEW MCX91A", "Fxx (2 cifre, es. F01)", "BZ1 17Nm"),
    "818M2": ("818U2", "SEW MCX91A", "Fxx (2 cifre)", None),
    "820M2": ("820U2", "SEW MCX91A", "Fxx (2 cifre)", "BZ05 3.2Nm"),
}


def _lookup_drive_for_motor(motor_tag: str) -> str | None:
    """Look up drive info for a motor TAG. Returns a compact one-liner."""
    info = _DRIVE_LOOKUP.get(motor_tag)
    if not info:
        return None
    drive_tag, drive_type, fault_fmt, brake = info
    line = f"Motor {motor_tag} → Drive {drive_tag} ({drive_type}), fault codes: {fault_fmt}"
    if brake:
        line += f", FRENO: {brake} (verificare SEMPRE stato freno)"
    return line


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
            "active_motor": None,       # detected motor TAG (e.g. "816M2")
            "active_drive_info": None,  # resolved drive info string
            # ── MACHINE STATE (persistent across conversation) ──
            "brake_status": None,       # None/"ok"/"stuck"/"not_releasing"/"unknown"
            "obstruction_detected": None, # None/True/False
            "obstruction_removed": None,  # None/True/False
            "reset_done": False,          # drive/alarm reset performed
            "drive_fault_code": None,     # actual fault code read (e.g. "F01", "F0003")
            "drive_fault_cleared": False, # fault cleared after fix
            "manual_test_result": None,   # None/"ok"/"blocked"/"heavy"/"noises"
            "auto_test_result": None,     # None/"ok"/"fail"/"alarm_returns"
            "lubrication_checked": False, # lubrication verified
            "coupling_checked": False,    # giunto/cinghia verified
            "wiring_checked": False,      # motor wiring/connections verified
            # ── CONFIRMED ACTIONS (anti-repetition) ──
            "confirmed_actions": [],      # list of action strings confirmed done
            # ── STEP TRACKING (repetition detection) ──
            "step_numbers_produced": [],   # every STEP N the model produced (inc. repeats)
            # ── ROOT CAUSE (operator found the problem) ──
            "root_cause_found": False,     # operator explicitly reported root cause
            "root_cause_description": None, # short description of what they found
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
            state["step_number"] = 1  # Soft auto-increment: 0 → 1
            logger.info(f"[State {session_id}] Alarm confirmed, step → 1")
    
    # ── Track safety verification (user says "a" after STEP 1) ──
    elif state["step_number"] <= 1 and not state["safety_verified"]:
        if is_short_confirm:
            state["safety_verified"] = True
            state["step_number"] = 2  # Soft auto-increment: 1 → 2
            logger.info(f"[State {session_id}] Safety verified, step → 2")
    
    # ── For step >= 2: NO auto-increment ──
    # The LLM decides whether to advance, stay, or pivot.
    # _process_assistant_output() syncs step_number from the model's output.
    # This restores adaptive reasoning — the model is not forced forward.
    
    # ── Track findings from user free-form text ──
    if is_freeform:
        finding = user_msg.strip()
        if finding not in state["findings"]:
            state["findings"].append(finding)
            if len(state["findings"]) > 10:
                state["findings"] = state["findings"][-10:]
    
    # ── Extract MACHINE STATE from user input ──
    _extract_machine_state(state, user_lower, user_msg)
    
    # ── Detect motor TAG from user message (if not yet known) ──
    if not state.get("active_motor"):
        motor_tags = _extract_motor_tags(user_msg)
        for tag in motor_tags:
            drive_info = _lookup_drive_for_motor(tag)
            if drive_info:
                state["active_motor"] = tag
                state["active_drive_info"] = drive_info
                logger.info(f"[State {session_id}] Motor from user input: {tag} → {drive_info}")
                break


def _extract_machine_state(state: dict, user_lower: str, user_raw: str):
    """Extract machine state signals from user input.

    Detects operator confirmations about physical checks, test results,
    and fault statuses.  Updates ``state`` dict in-place and appends to
    ``confirmed_actions`` for anti-repetition.
    """
    import re

    # ── Brake status ──
    brake_ok_patterns = (
        r'freno\s+(ok|libero|rilascia|funziona|si\s+rilascia|apre)',
        r'brake\s+(ok|release|free|works)',
        r'freno\s+(si\s+)?sblocca',
    )
    brake_bad_patterns = (
        r'freno\s+(bloccato|non\s+rilascia|non\s+si\s+apre|non\s+sblocca|duro|stuck)',
        r'brake\s+(stuck|not\s+releas|blocked|locked)',
        r'freno\s+non\s+(ok|funziona)',
    )
    for pat in brake_ok_patterns:
        if re.search(pat, user_lower):
            state["brake_status"] = "ok"
            _confirm_action(state, "brake_check_ok")
            break
    for pat in brake_bad_patterns:
        if re.search(pat, user_lower):
            state["brake_status"] = "stuck"
            _confirm_action(state, "brake_check_stuck")
            break

    # ── Obstruction / blocco meccanico ──
    if re.search(r'(ostruzion|bloccato|incastr|inceppat|materiale\s+blocc|jamm|obstruct|stuck\s+material)', user_lower):
        state["obstruction_detected"] = True
        _confirm_action(state, "obstruction_found")
    if re.search(r'(rimoss[oa]|tolto|liberat[oa]|pulito|sgombr|obstruction\s+removed|cleared)', user_lower):
        state["obstruction_removed"] = True
        _confirm_action(state, "obstruction_removed")

    # ── Reset done ──
    if re.search(r'(reset\s+(fatto|done|ok|eseguito)|ho\s+resettato|fatto\s+reset|drive\s+reset)', user_lower):
        state["reset_done"] = True
        _confirm_action(state, "reset_done")

    # ── Drive fault code ──
    # Only detect fault codes when user explicitly mentions reading from drive/display
    fault_context = re.search(r'(display|diagnostica|drive|inverter|servo|fault|errore)\s', user_lower)
    if fault_context:
        fault_match = re.search(r'\b(F\d{1,4})\b', user_raw, re.IGNORECASE)
        if fault_match and state.get("alarm_code"):
            code = fault_match.group(1).upper()
            if code != state["alarm_code"]:  # don't confuse alarm code with drive fault
                state["drive_fault_code"] = code
                _confirm_action(state, f"drive_fault_read_{code}")
    if re.search(r'(fault\s+clear|nessun\s+(fault|errore)|display\s+(ok|pulito|nessun)|no\s+fault|drive\s+ok|inverter\s+ok)', user_lower):
        state["drive_fault_cleared"] = True
        _confirm_action(state, "drive_fault_cleared")

    # ── Manual test result ──
    if re.search(r'(muove\s+(bene|liscio|ok|libero)|gira\s+(bene|libero|liscio)|movimento\s+(ok|libero|liscio|fluido|regolare)|manuale?\s+(ok|bene|liscio|funziona)|smooth|free\s+movement|manual.*ok)', user_lower):
        state["manual_test_result"] = "ok"
        _confirm_action(state, "manual_test_ok")
    elif re.search(r'(non\s+(si\s+)?muove|movimento\s+(bloccato|duro|pesante)|non\s+gira|bloccato\s+meccanica)', user_lower):
        # Only set "blocked" for explicit movement-related statements, not generic "duro"
        if not state["manual_test_result"]:
            state["manual_test_result"] = "blocked"
            _confirm_action(state, "manual_test_blocked")

    # ── Auto test result ──
    if re.search(r'(auto.*ok|automatico.*ok|ciclo.*ok|funziona\s+in\s+auto|auto.*funziona|ripart)', user_lower):
        state["auto_test_result"] = "ok"
        _confirm_action(state, "auto_test_ok")
    elif re.search(r'(auto.*fail|auto.*non|alarm.*ritorn|alarm.*torna|stess[oa]\s+alarm|stesso\s+errore|ricade|rifar)', user_lower):
        state["auto_test_result"] = "fail"
        _confirm_action(state, "auto_test_fail")

    # ── Lubrication ──
    if re.search(r'(lubrificazion[ei]\s+(ok|fatt[ao]|verificat[ao]|bene)|ingrassato|oliato|grease\s+ok|lubrication\s+ok)', user_lower):
        state["lubrication_checked"] = True
        _confirm_action(state, "lubrication_ok")

    # ── Coupling (giunto, cinghia) ──
    if re.search(r'(giunto\s+(ok|integr|bene)|cinghia\s+(ok|tesa|integr|bene)|coupling\s+ok|puleggia\s+(ok|allineat))', user_lower):
        state["coupling_checked"] = True
        _confirm_action(state, "coupling_ok")

    # ── Wiring / connections ──
    if re.search(r'(cablaggio\s+(ok|verificat|bene)|connession[ei]\s+(ok|sald|verificat|bene)|wiring\s+ok|morsett[io]\s+(ok|sald|serrat))', user_lower):
        state["wiring_checked"] = True
        _confirm_action(state, "wiring_ok")

    # ── Root cause found by operator ──
    root_cause_patterns = [
        (r'(giunto|accoppiamento)\s+(rotto|spaccato|danneggiato|crepato)', 'giunto rotto/danneggiato'),
        (r'cuscinetto\s+.{0,20}(rotto|consumato|usurato|gioco|danneggiato|sostituire)', 'cuscinetto danneggiato'),
        (r'fusibile\s+(bruciato|saltato|rotto|interrotto)', 'fusibile bruciato'),
        (r'(mattone|materiale|prodotto|teglia|pietra)\s+.{0,15}(incastrat|blocc|inceppat)', 'ostruzione meccanica trovata'),
        (r'(cavo|filo|cablaggio)\s+.{0,15}(rotto|staccato|interrotto|danneggiato|scollegato)', 'cablaggio danneggiato'),
        (r'(cinghia|catena)\s+.{0,15}(rotta|spezzata|sfilata|consumata|allentata)', 'cinghia/catena danneggiata'),
        (r'(finecorsa|sensore)\s+.{0,15}(staccato|rotto|scollegato|danneggiato)', 'sensore/finecorsa danneggiato'),
        (r'manca\s+(la\s+)?(\d+\s*V|tensione|alimentazione)', 'alimentazione mancante'),
        (r'parte\s+spaccata', 'componente spaccato'),
    ]
    if not state.get("root_cause_found"):
        for pat, desc in root_cause_patterns:
            if re.search(pat, user_lower):
                state["root_cause_found"] = True
                state["root_cause_description"] = desc
                _confirm_action(state, "root_cause_identified")
                break

    # ── Generic "ok"/"si"/"a" — DO NOT mark as confirmed action ──
    # These are acknowledgements, NOT evidence of execution.
    # Only specific patterns above (brake_ok, manual_test_ok, etc.) should
    # register confirmed actions. This prevents false positives.


def _confirm_action(state: dict, action: str):
    """Record a confirmed action (idempotent)."""
    if action not in state["confirmed_actions"]:
        state["confirmed_actions"].append(action)
        if len(state["confirmed_actions"]) > 30:
            state["confirmed_actions"] = state["confirmed_actions"][-30:]


def _extract_motor_tags(text: str) -> list[str]:
    """Extract motor TAGs (e.g. 816M2, 100M2) from text."""
    import re
    return list(set(re.findall(r'\b(\d{3}M2)\b', text)))


def _process_assistant_output(session_id: str, assistant_msg: str):
    """Process assistant output AFTER generating the response.
    
    Syncs step_number from what the model actually produced, stores
    a summary of the step, and detects active motor/drive.
    Called AFTER the model generates a response.
    """
    import re
    state = _get_session_state(session_id)
    
    # Strip <think>...</think> to get the visible answer only
    clean_msg = assistant_msg
    think_match = re.search(r'<think>.*?</think>', clean_msg, re.DOTALL)
    if think_match:
        clean_msg = clean_msg[think_match.end():].strip()
    
    # ── Detect motor TAG from assistant output (if not yet known) ──
    if not state.get("active_motor"):
        motor_tags = _extract_motor_tags(clean_msg)
        for tag in motor_tags:
            drive_info = _lookup_drive_for_motor(tag)
            if drive_info:
                state["active_motor"] = tag
                state["active_drive_info"] = drive_info
                logger.info(f"[State {session_id}] Active motor detected: {tag} → {drive_info}")
                break
    
    # Sync step number from assistant's output (only advance, never go back)
    # Support sub-steps: STEP 3, STEP 3a, STEP 3b, etc.
    step_match = re.search(r'STEP\s+(\d+)([a-z])?', clean_msg, re.IGNORECASE)
    if step_match:
        produced_step = int(step_match.group(1))
        sub_step = (step_match.group(2) or "").lower()  # "", "a", "b", "c"
        step_id = f"{produced_step}{sub_step}" if sub_step else str(produced_step)
        # Track ALL produced step IDs (including sub-steps and repeats)
        state.setdefault("step_numbers_produced", []).append(step_id)
        if produced_step > state["step_number"]:
            state["step_number"] = produced_step
            logger.info(f"[State {session_id}] Step synced to {step_id} from assistant output")
        elif produced_step == state["step_number"] and not sub_step:
            repeat_count = state["step_numbers_produced"].count(step_id)
            if repeat_count > 1:
                logger.warning(f"[State {session_id}] STEP {step_id} repeated {repeat_count} times!")
        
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
            "Use your full knowledge of the BKR-G-L 4000x32 machine architecture.\n"
            "Cross-reference component codes, drives, zones, and specs.\n"
            "If they mention an alarm later, you will switch to DIAGNOSTIC mode."
        )
    
    # ── DIAGNOSTIC MODE: step-by-step ──
    parts = [f"MODE: DIAGNOSTIC (alarm procedure)"]
    parts.append(f"ACTIVE ALARM: {state['alarm_code']}")
    
    if state["category"]:
        parts.append(f"Category: {state['category']}")
    if state["zone"]:
        parts.append(f"Zone: {state['zone']}")
    
    # ── Active drive info (precise, from lookup) ──
    if state.get("active_drive_info"):
        parts.append(f"ACTIVE DRIVE: {state['active_drive_info']}")
        parts.append("USE THIS DRIVE INFO: when mentioning the drive, use the EXACT TAG, model, and fault code format shown above. Do NOT mix G120C and MCX91A formats.")
    
    parts.append(f"Current step: {state['step_number']}")
    parts.append(f"Alarm confirmed: {'Yes' if state['alarm_confirmed'] else 'No — ask for confirmation'}")
    parts.append(f"Safety verified: {'Yes' if state['safety_verified'] else 'No — must verify before physical actions'}")
    
    # ── MACHINE STATE (persistent situational awareness) ──
    machine_state_lines = []
    if state.get("brake_status"):
        machine_state_lines.append(f"Freno: {state['brake_status']}")
    if state.get("obstruction_detected") is not None:
        obs = "SI" if state["obstruction_detected"] else "NO"
        machine_state_lines.append(f"Ostruzione rilevata: {obs}")
    if state.get("obstruction_removed") is not None:
        machine_state_lines.append(f"Ostruzione rimossa: {'SI' if state['obstruction_removed'] else 'NO'}")
    if state.get("drive_fault_code"):
        machine_state_lines.append(f"Fault drive letto: {state['drive_fault_code']}")
    if state.get("drive_fault_cleared"):
        machine_state_lines.append("Fault drive: CLEARED")
    if state.get("reset_done"):
        machine_state_lines.append("Reset: ESEGUITO")
    if state.get("manual_test_result"):
        machine_state_lines.append(f"Test manuale: {state['manual_test_result']}")
    if state.get("auto_test_result"):
        machine_state_lines.append(f"Test automatico: {state['auto_test_result']}")
    if state.get("lubrication_checked"):
        machine_state_lines.append("Lubrificazione: VERIFICATA OK")
    if state.get("coupling_checked"):
        machine_state_lines.append("Giunto/cinghia: VERIFICATO OK")
    if state.get("wiring_checked"):
        machine_state_lines.append("Cablaggio/connessioni: VERIFICATO OK")
    
    if machine_state_lines:
        parts.append("MACHINE STATE (stato attuale della macchina):")
        for msl in machine_state_lines:
            parts.append(f"  ✓ {msl}")
    
    # ── ROOT CAUSE (if operator found it) ──
    if state.get("root_cause_found") and state.get("root_cause_description"):
        parts.append(f"*** ROOT CAUSE FOUND: {state['root_cause_description']} ***")
        parts.append(">>> L'operatore ha TROVATO la causa del guasto.")
        parts.append(">>> NON fare altre verifiche diagnostiche — procedi alla RIPARAZIONE.")
        parts.append(">>> Dopo la riparazione: 1 solo step di verifica + chiusura.")

    if state["findings"]:
        parts.append("OPERATOR FINDINGS (use these to reason about the next step):")
        for i, finding in enumerate(state["findings"][-7:], 1):
            parts.append(f"  {i}. {finding}")
    
    # ── Completed steps summary (prevents repetition) ──
    if state["completed_steps"]:
        parts.append("COMPLETED STEPS (do NOT repeat these — analyze what was done and what's LEFT):")
        for step_summary in state["completed_steps"]:
            parts.append(f"  - {step_summary}")
    
    # ── Confirmed actions (ANTI-REPETITION) ──
    if state.get("confirmed_actions"):
        parts.append("CONFIRMED ACTIONS (these are DONE — NEVER re-propose unless new evidence contradicts them):")
        action_labels = {
            "brake_check_ok": "Freno verificato → OK",
            "brake_check_stuck": "Freno verificato → BLOCCATO",
            "obstruction_found": "Ostruzione trovata",
            "obstruction_removed": "Ostruzione rimossa",
            "reset_done": "Reset eseguito",
            "drive_fault_cleared": "Fault drive resettato",
            "manual_test_ok": "Test manuale → movimento OK",
            "manual_test_blocked": "Test manuale → bloccato/pesante",
            "auto_test_ok": "Test automatico → OK",
            "auto_test_fail": "Test automatico → fallito/allarme ritorna",
            "lubrication_ok": "Lubrificazione verificata OK",
            "coupling_ok": "Giunto/cinghia verificato OK",
            "wiring_ok": "Cablaggio/connessioni verificato OK",
        }
        for action in state["confirmed_actions"]:
            label = action_labels.get(action, action)
            parts.append(f"  ✗ {label}")
        parts.append(">>> REGOLA ANTI-RIPETIZIONE: Non proporre MAI azioni già confermate sopra, salvo nuove evidenze contrarie.")
    
    # ── Diagnostic progress awareness ──
    if state["step_number"] >= 3:
        total_findings = len(state["findings"])
        confirmed_count = len(state.get("confirmed_actions", []))
        parts.append(f"DIAGNOSTIC PROGRESS: {state['step_number']} steps, {total_findings} observations, {confirmed_count} confirmed actions.")
        if total_findings >= 3 or confirmed_count >= 3:
            parts.append("You have significant data. START NARROWING hypotheses based on all evidence. SKIP categories already confirmed OK.")
    
    # ── Hypothesis tracking (derived from confirmed actions) ──
    if state["step_number"] >= 2 and not state.get("root_cause_found"):
        mech_done = []
        mech_remaining = []
        elec_done = []
        
        if state.get("manual_test_result") == "ok":
            mech_done.append("movimento manuale OK \u2192 ostruzione ESCLUSA")
        elif state.get("manual_test_result") == "blocked":
            mech_done.append("movimento manuale BLOCCATO \u2192 causa meccanica PROBABILE")
        if state.get("lubrication_checked"):
            mech_done.append("lubrificazione OK")
        if state.get("coupling_checked"):
            mech_done.append("giunto/cinghia OK \u2192 accoppiamento ESCLUSO")
        if state.get("brake_status") == "ok":
            mech_done.append("freno OK \u2192 freno ESCLUSO come causa")
        elif state.get("brake_status") == "stuck":
            mech_done.append("freno BLOCCATO \u2192 causa freno PROBABILE")
        if state.get("obstruction_detected"):
            mech_done.append("ostruzione TROVATA \u2192 causa meccanica CONFERMATA")
        
        if not state.get("manual_test_result"):
            mech_remaining.append("test manuale")
        if not state.get("lubrication_checked"):
            mech_remaining.append("lubrificazione")
        if not state.get("coupling_checked"):
            mech_remaining.append("giunto/accoppiamento")
        
        if state.get("drive_fault_code"):
            elec_done.append(f"fault drive letto: {state['drive_fault_code']}")
        if state.get("wiring_checked"):
            elec_done.append("cablaggio OK")
        
        parts.append("HYPOTHESIS TRACKING (use this to update your ANALISI CAUSALE):")
        if mech_done:
            parts.append(f"  Verifiche MECCANICHE completate: {'; '.join(mech_done)}")
        if mech_remaining:
            parts.append(f"  Verifiche MECCANICHE rimanenti: {', '.join(mech_remaining)}")
        elif mech_done:
            parts.append("  >>> Tutte le verifiche MECCANICHE completate \u2014 passa a ELETTRICHE se necessario")
        if elec_done:
            parts.append(f"  Verifiche ELETTRICHE completate: {'; '.join(elec_done)}")
    
    # ── Step repetition detection (supports sub-steps like "3a", "3b") ──
    step_counts: Dict[str, int] = {}
    for sn in state.get("step_numbers_produced", []):
        sn_str = str(sn)
        step_counts[sn_str] = step_counts.get(sn_str, 0) + 1
    repeated = {k: v for k, v in step_counts.items() if v > 1}
    if repeated:
        parts.append("*** STEP REPETITION ALERT ***")
        for step_id, count in repeated.items():
            parts.append(f"  STEP {step_id} was produced {count} times \u2014 STOP REPEATING IT.")
        parts.append(">>> You MUST advance to a NEW step number (or sub-step like Na, Nb). Do NOT re-propose the same step.")
        parts.append(">>> If the operator answered with free text, INTERPRET it as a valid response and ADVANCE.")

    # ── Explicit instruction about what to do NEXT ──
    # The LLM controls diagnostic flow — these are hints, not commands.
    if not state["alarm_confirmed"]:
        parts.append(">>> NEXT: Present STEP 0 (identification). Ask operator to confirm the alarm.")
    elif not state["safety_verified"]:
        parts.append(">>> NEXT: Present STEP 1 (safety). Verify zone is safe before physical actions.")
    else:
        next_step = state['step_number'] + 1
        parts.append(f">>> Last step was: {state['step_number']}. Next: STEP {next_step} (or sub-step {state['step_number']}a/{state['step_number']}b for deeper investigation).")
        parts.append(">>> Start with ANALISI CAUSALE block, then give the next instruction.")
        parts.append(">>> ADVANCE when category is resolved. Use sub-steps (Na, Nb) to deepen within a category.")
        parts.append(">>> Check HYPOTHESIS TRACKING, MACHINE STATE, and CONFIRMED ACTIONS \u2014 only propose checks not yet done.")
    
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


# (StatefulChatRequest/Response removed — unified into /chat/completions)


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
            
            # Handle empty response (e.g., model thinking consumed all tokens)
            if not assistant_response.strip():
                fallback = "Mi scusi, si è verificato un problema nella generazione della risposta. Può ripetere l'ultima informazione?"
                fallback_chunk = json.dumps({
                    "id": f"chatcmpl-{int(time.time())}",
                    "object": "chat.completion.chunk",
                    "choices": [{"delta": {"content": fallback}, "index": 0}]
                })
                yield f"data: {fallback_chunk}\n\n"
                assistant_response = fallback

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

    # Handle empty response
    if not full_response.strip():
        full_response = "Mi scusi, si è verificato un problema nella generazione della risposta. Può ripetere l'ultima informazione?"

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


# ===================== EXPORT CHAT CONVERSATION =====================

class ChatExportRequest(BaseModel):
    session_id: str
    messages: list
    model: str = ""
    rating: int = 0
    notes: str = ""


@router.post("/chat/export")
async def export_chat(request: ChatExportRequest):
    """Export a chat conversation as a Markdown file in test_results/."""
    from datetime import datetime

    project_root = Path(__file__).resolve().parent.parent.parent.parent.parent.parent
    results_dir = project_root / "test_results"
    results_dir.mkdir(exist_ok=True)

    now = datetime.now()
    timestamp = now.strftime("%Y%m%d_%H%M%S")
    filename = f"manual_test_{timestamp}.md"
    filepath = results_dir / filename

    # Build markdown content
    lines = []
    lines.append(f"# AriA — Test Manuale")
    lines.append(f"")
    lines.append(f"- **Data:** {now.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"- **Session ID:** {request.session_id}")
    lines.append(f"- **Modello:** {request.model}")
    lines.append(f"- **Messaggi totali:** {len(request.messages)}")
    if request.rating > 0:
        stars = '\u2b50' * request.rating
        lines.append(f"- **Valutazione:** {stars} ({request.rating}/5)")
    if request.notes:
        lines.append(f"- **Note:** {request.notes}")
    lines.append(f"")
    lines.append(f"---")
    lines.append(f"")

    turn = 0
    for msg in request.messages:
        role = msg.get("role", "unknown")
        content = msg.get("content", "")

        if role == "user":
            turn += 1
            lines.append(f"## Turno {turn}")
            lines.append(f"")
            lines.append(f"**Operatore:**")
            lines.append(f"")
            lines.append(f"> {content}")
            lines.append(f"")
        elif role == "assistant":
            msg_rating = msg.get("rating", 0)
            lines.append(f"**AriA:**")
            lines.append(f"")
            lines.append(content)
            lines.append(f"")
            if msg_rating and msg_rating > 0:
                rating_stars = '\u2b50' * msg_rating
                lines.append(f"> {rating_stars} **Valutazione risposta: {msg_rating}/5**")
                lines.append(f"")
            lines.append(f"---")
            lines.append(f"")

    md_content = "\n".join(lines)
    filepath.write_text(md_content, encoding="utf-8")

    logger.info(f"Chat exported to {filepath} ({len(request.messages)} messages)")

    return JSONResponse(content={
        "status": "ok",
        "filename": filename,
        "path": str(filepath),
        "messages_count": len(request.messages),
    })


# /chat/stateful endpoint REMOVED
# Unified architecture: all chat goes through /chat/completions
# which uses _session_state + machine state + anti-repetition.
# See ARCHITECTURAL PROBLEMS AND SOLUTIONS doc for rationale.
