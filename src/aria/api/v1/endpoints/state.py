"""Session state management for diagnostic conversations.

Tracks the diagnostic state machine per session, including:
- Alarm identification and classification
- Step-by-step diagnostic flow tracking
- Machine state (brake, obstruction, drive faults, test results)
- Anti-repetition via confirmed actions
- Root cause detection

The state machine operates in two modes:
- REFERENCE: Direct answers to general questions (no step flow)
- DIAGNOSTIC: Step-by-step alarm diagnosis with full state tracking
"""

import logging
import re
from typing import Dict, List

from .drive_lookup import lookup_drive_for_motor

logger = logging.getLogger(__name__)

# ===================== SERVER-SIDE THREAD STORAGE =====================
# Stores full conversation history per session_id
_thread_store: Dict[str, List[dict]] = {}
MAX_THREAD_MESSAGES = 100  # Max messages per thread

# ===================== CONVERSATION STATE TRACKING =====================
# Tracks diagnostic state per session (alarm, step, safety, etc.)
_session_state: Dict[str, dict] = {}


def get_session_state(session_id: str) -> dict:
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


def _confirm_action(state: dict, action: str):
    """Record a confirmed action (idempotent)."""
    if action not in state["confirmed_actions"]:
        state["confirmed_actions"].append(action)
        if len(state["confirmed_actions"]) > 30:
            state["confirmed_actions"] = state["confirmed_actions"][-30:]


def _extract_motor_tags(text: str) -> list[str]:
    """Extract motor TAGs (e.g. 816M2, 100M2) from text."""
    return list(set(re.findall(r'\b(\d{3}M2)\b', text)))


def _extract_machine_state(state: dict, user_lower: str, user_raw: str):
    """Extract machine state signals from user input.

    Detects operator confirmations about physical checks, test results,
    and fault statuses.  Updates ``state`` dict in-place and appends to
    ``confirmed_actions`` for anti-repetition.
    """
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
    fault_context = re.search(r'(display|diagnostica|drive|inverter|servo|fault|errore)\s', user_lower)
    if fault_context:
        fault_match = re.search(r'\b(F\d{1,4})\b', user_raw, re.IGNORECASE)
        if fault_match and state.get("alarm_code"):
            code = fault_match.group(1).upper()
            if code != state["alarm_code"]:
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


def process_user_input(session_id: str, user_msg: str):
    """Process user input BEFORE generating the response.

    Detects query mode (diagnostic vs reference) and updates state
    accordingly. Diagnostic mode uses step tracking; reference mode
    allows direct answers without step flow.
    """
    state = get_session_state(session_id)
    user_lower = user_msg.lower().strip()

    # ── Detect alarm code from user message ──
    alarm_detected_now = False
    if not state["alarm_code"]:
        alarm_match = re.search(r'\b(F\d{3,})\b', user_msg, re.IGNORECASE)
        if alarm_match:
            alarm_detected_now = True
            state["alarm_code"] = alarm_match.group(1).upper()
            state["mode"] = "diagnostic"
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
    is_short_confirm = user_lower in (
        'a', 'b', 'c', 'd', 'si', 'yes', 'sim', 'a)', 'a.', 'b)', 'b.', 'c)', 'c.',
        'd)', 'd.', 'ok', 'fatto', 'confermo', 'done', 'avanti', 'next', 'prosegui',
        'continua',
    )
    is_freeform = not is_short_confirm and len(user_lower) > 3

    # ── Track alarm confirmation (user says "a"/"si" after STEP 0) ──
    if state["alarm_code"] and state["step_number"] == 0 and not state["alarm_confirmed"]:
        if is_short_confirm:
            state["alarm_confirmed"] = True
            state["step_number"] = 1
            logger.info(f"[State {session_id}] Alarm confirmed, step → 1")

    # ── Track safety verification (user says "a" after STEP 1) ──
    elif state["step_number"] <= 1 and not state["safety_verified"]:
        if is_short_confirm:
            state["safety_verified"] = True
            state["step_number"] = 2
            logger.info(f"[State {session_id}] Safety verified, step → 2")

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
            drive_info = lookup_drive_for_motor(tag)
            if drive_info:
                state["active_motor"] = tag
                state["active_drive_info"] = drive_info
                logger.info(f"[State {session_id}] Motor from user input: {tag} → {drive_info}")
                break


def process_assistant_output(session_id: str, assistant_msg: str):
    """Process assistant output AFTER generating the response.

    Syncs step_number from what the model actually produced, stores
    a summary of the step, and detects active motor/drive.
    """
    state = get_session_state(session_id)

    # Strip <think>...</think> to get the visible answer only
    clean_msg = assistant_msg
    think_match = re.search(r'<think>.*?</think>', clean_msg, re.DOTALL)
    if think_match:
        clean_msg = clean_msg[think_match.end():].strip()

    # ── Detect motor TAG from assistant output (if not yet known) ──
    if not state.get("active_motor"):
        motor_tags = _extract_motor_tags(clean_msg)
        for tag in motor_tags:
            drive_info = lookup_drive_for_motor(tag)
            if drive_info:
                state["active_motor"] = tag
                state["active_drive_info"] = drive_info
                logger.info(f"[State {session_id}] Active motor detected: {tag} → {drive_info}")
                break

    # Sync step number from assistant's output (only advance, never go back)
    step_match = re.search(r'STEP\s+(\d+)([a-z])?', clean_msg, re.IGNORECASE)
    if step_match:
        produced_step = int(step_match.group(1))
        sub_step = (step_match.group(2) or "").lower()
        step_id = f"{produced_step}{sub_step}" if sub_step else str(produced_step)
        state.setdefault("step_numbers_produced", []).append(step_id)
        if produced_step > state["step_number"]:
            state["step_number"] = produced_step
            logger.info(f"[State {session_id}] Step synced to {step_id} from assistant output")
        elif produced_step == state["step_number"] and not sub_step:
            repeat_count = state["step_numbers_produced"].count(step_id)
            if repeat_count > 1:
                logger.warning(f"[State {session_id}] STEP {step_id} repeated {repeat_count} times!")

        # Store a compact summary of what this step covered
        step_title_match = re.search(
            r'STEP\s+\d+\s*[—\-–]\s*(.+?)(?:\n|$)', clean_msg, re.IGNORECASE
        )
        step_title = step_title_match.group(1).strip() if step_title_match else ""
        lines = [l.strip() for l in clean_msg.split('\n') if l.strip()]
        instruction = lines[1] if len(lines) > 1 else ""

        summary = f"STEP {produced_step}: {step_title}"
        if instruction:
            summary += f" — {instruction[:120]}"

        existing_steps = {s.split(':')[0].strip() for s in state["completed_steps"]}
        step_key = f"STEP {produced_step}"
        if step_key not in existing_steps:
            state["completed_steps"].append(summary)
            if len(state["completed_steps"]) > 15:
                state["completed_steps"] = state["completed_steps"][-15:]


def format_conversation_state(session_id: str) -> str:
    """Format the conversation state for prompt injection.

    Returns a compact state summary that tells the LLM where we are.
    Two modes:
    - REFERENCE: direct answers, no step flow
    - DIAGNOSTIC: step-by-step alarm diagnosis
    """
    state = get_session_state(session_id)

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
            mech_done.append("movimento manuale OK → ostruzione ESCLUSA")
        elif state.get("manual_test_result") == "blocked":
            mech_done.append("movimento manuale BLOCCATO → causa meccanica PROBABILE")
        if state.get("lubrication_checked"):
            mech_done.append("lubrificazione OK")
        if state.get("coupling_checked"):
            mech_done.append("giunto/cinghia OK → accoppiamento ESCLUSO")
        if state.get("brake_status") == "ok":
            mech_done.append("freno OK → freno ESCLUSO come causa")
        elif state.get("brake_status") == "stuck":
            mech_done.append("freno BLOCCATO → causa freno PROBABILE")
        if state.get("obstruction_detected"):
            mech_done.append("ostruzione TROVATA → causa meccanica CONFERMATA")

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
            parts.append("  >>> Tutte le verifiche MECCANICHE completate — passa a ELETTRICHE se necessario")
        if elec_done:
            parts.append(f"  Verifiche ELETTRICHE completate: {'; '.join(elec_done)}")

    # ── Step repetition detection ──
    step_counts: dict[str, int] = {}
    for sn in state.get("step_numbers_produced", []):
        sn_str = str(sn)
        step_counts[sn_str] = step_counts.get(sn_str, 0) + 1
    repeated = {k: v for k, v in step_counts.items() if v > 1}
    if repeated:
        parts.append("*** STEP REPETITION ALERT ***")
        for step_id, count in repeated.items():
            parts.append(f"  STEP {step_id} was produced {count} times — STOP REPEATING IT.")
        parts.append(">>> You MUST advance to a NEW step number (or sub-step like Na, Nb). Do NOT re-propose the same step.")
        parts.append(">>> If the operator answered with free text, INTERPRET it as a valid response and ADVANCE.")

    # ── Explicit instruction about what to do NEXT ──
    if not state["alarm_confirmed"]:
        parts.append(">>> NEXT: Present STEP 0 (identification). Ask operator to confirm the alarm.")
    elif not state["safety_verified"]:
        parts.append(">>> NEXT: Present STEP 1 (safety). Verify zone is safe before physical actions.")
    else:
        next_step = state['step_number'] + 1
        parts.append(f">>> Last step was: {state['step_number']}. Next: STEP {next_step} (or sub-step {state['step_number']}a/{state['step_number']}b for deeper investigation).")
        parts.append(">>> Start with ANALISI CAUSALE block, then give the next instruction.")
        parts.append(">>> ADVANCE when category is resolved. Use sub-steps (Na, Nb) to deepen within a category.")
        parts.append(">>> Check HYPOTHESIS TRACKING, MACHINE STATE, and CONFIRMED ACTIONS — only propose checks not yet done.")

    if state["resolution_started"]:
        parts.append("Status: Resolution in progress")

    return "\n".join(parts)


# ===================== THREAD MANAGEMENT =====================

def get_thread(session_id: str) -> list[dict]:
    """Get or create a conversation thread."""
    if session_id not in _thread_store:
        _thread_store[session_id] = []
    return _thread_store[session_id]


def append_to_thread(session_id: str, role: str, content: str):
    """Append a message to the thread and enforce max size."""
    thread = get_thread(session_id)
    thread.append({"role": role, "content": content})
    if len(thread) > MAX_THREAD_MESSAGES:
        _thread_store[session_id] = thread[-MAX_THREAD_MESSAGES:]


def build_full_messages(session_id: str, incoming_messages: list) -> list:
    """Build full message list from thread + incoming messages.

    Strategy:
    - If session_id is provided, merge thread history with new message
    - The incoming messages may contain only the last user message (UI shortcut)
      or the full history (OpenAI-compatible client)
    - We detect which case and build accordingly
    """
    from aria.api.v1.schemas.chat import ChatMessage

    thread = get_thread(session_id)

    # Extract the new user message (always the last one)
    new_user_msg = incoming_messages[-1]

    # Check if frontend already sent full history (multiple messages)
    if len(incoming_messages) > 1:
        for msg in incoming_messages:
            msg_dict = {"role": msg.role, "content": msg.content}
            if msg_dict not in thread:
                thread.append(msg_dict)
        if len(thread) > MAX_THREAD_MESSAGES:
            _thread_store[session_id] = thread[-MAX_THREAD_MESSAGES:]
        return [ChatMessage(role=m["role"], content=m["content"]) for m in thread]

    # Frontend sent only the new message - use server thread for history
    append_to_thread(session_id, new_user_msg.role, new_user_msg.content)
    return [ChatMessage(role=m["role"], content=m["content"]) for m in _thread_store[session_id]]
