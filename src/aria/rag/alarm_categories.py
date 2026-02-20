"""Alarm category classification for BKR-G-L 4000x32.

Maps alarm code ranges to categories. Used to inject category-specific
diagnostic hints into the prompt so the LLM focuses on the right domain.
"""

import re
from dataclasses import dataclass


@dataclass
class AlarmCategory:
    """Alarm category with diagnostic hints."""
    name: str
    zone: str
    typical_causes: list[str]
    first_checks: list[str]
    components_involved: list[str]


# ── Category definitions ──────────────────────────────────────────────

CATEGORIES = {
    "torque": AlarmCategory(
        name="Torque / Mechanical overload",
        zone="Motor drive",
        typical_causes=[
            "Mechanical obstruction on roller path",
            "Seized or damaged bearing",
            "Altered inverter torque parameters",
            "Belt/chain misalignment or excessive tension",
        ],
        first_checks=[
            "Visual: any obstruction, broken parts, product buildup?",
            "Manual rotation: does the shaft turn freely?",
            "Inverter display: read fault code",
            "Motor temperature: hot to the touch?",
        ],
        components_involved=["Motor (M*)", "Inverter (G*)", "Bearings", "Rollers/chains"],
    ),
    "safety": AlarmCategory(
        name="Safety / E-Stop",
        zone="Safety circuit",
        typical_causes=[
            "E-stop button pressed and not released",
            "Safety relay tripped",
            "Light curtain interrupted",
            "Safety door interlock open",
        ],
        first_checks=[
            "Which e-stop button? Check all stations",
            "Button state: pulled out (released) or pushed in (active)?",
            "Safety relay status on panel",
            "Any light curtain blinking?",
        ],
        components_involved=["E-Stop buttons (SBE*)", "Safety relays (KS*)", "Light curtains", "Door interlocks"],
    ),
    "communication": AlarmCategory(
        name="Communication / PROFINET / IO-Link",
        zone="Network / field bus",
        typical_causes=[
            "Ethernet cable disconnected or damaged",
            "Inverter PROFINET module fault",
            "IO-Link master lost connection to sensor",
            "PLC communication timeout",
        ],
        first_checks=[
            "Inverter display: any communication error code?",
            "Ethernet LEDs: link light on or off?",
            "Cable condition: any visible damage?",
            "Other devices on same bus working?",
        ],
        components_involved=["Inverters (G*)", "PROFINET cables", "IO-Link masters", "PLC modules"],
    ),
    "door": AlarmCategory(
        name="Door / Safety interlock",
        zone="Access doors",
        typical_causes=[
            "Door not fully closed",
            "Door sensor misaligned",
            "Interlock switch damaged",
            "Access Request not cleared",
        ],
        first_checks=[
            "Door fully closed and latched?",
            "Door sensor LED: which state?",
            "Access Request button: what color/state?",
            "Any other doors open on the machine?",
        ],
        components_involved=["Door sensors", "Interlock switches", "Access Request buttons"],
    ),
    "temperature": AlarmCategory(
        name="Temperature / Over-temperature",
        zone="Heating zone",
        typical_causes=[
            "Thermocouple fault (open circuit or short)",
            "Burner malfunction",
            "Setpoint exceeded due to control issue",
            "Fan failure causing hot spot",
        ],
        first_checks=[
            "HMI: what temperature is displayed for this zone?",
            "HMI: what is the setpoint?",
            "Burner flame visible through inspection window?",
            "Fan running? Any unusual noise?",
        ],
        components_involved=["Thermocouples (TC*)", "Burners", "Fans (M*)", "Temperature controllers"],
    ),
    "burner": AlarmCategory(
        name="Burner fault",
        zone="Combustion system",
        typical_causes=[
            "Flame detection failure (UV sensor)",
            "Gas valve not opening",
            "Ignition failure",
            "Combustion air fan fault",
        ],
        first_checks=[
            "Burner controller display: what error code?",
            "Gas pressure gauge: normal reading?",
            "Flame visible through inspection window?",
            "Combustion air fan running?",
        ],
        components_involved=["Burner controllers", "Gas valves", "UV sensors", "Ignition transformers", "Air fans"],
    ),
    "position": AlarmCategory(
        name="Position / Timeout",
        zone="Motion control",
        typical_causes=[
            "Limit switch not reached within timeout",
            "Sensor misaligned or damaged",
            "Encoder fault",
            "Mechanical jam preventing movement completion",
        ],
        first_checks=[
            "Is the actuator/cylinder at the expected position?",
            "Sensor LED: detecting target or not?",
            "Any visible obstruction preventing full travel?",
            "Manual mode: does the axis move?",
        ],
        components_involved=["Limit switches", "Proximity sensors", "Encoders", "Cylinders/actuators"],
    ),
    "circuit_breaker": AlarmCategory(
        name="Circuit breaker tripped",
        zone="Electrical panel",
        typical_causes=[
            "Overcurrent (motor overload)",
            "Short circuit in wiring",
            "Earth fault / insulation failure",
            "Breaker wear / aging",
        ],
        first_checks=[
            "Panel: which breaker (QF/QM) is tripped?",
            "Breaker position: UP (on), DOWN (off), or MIDDLE (tripped)?",
            "Any burnt smell near the panel?",
            "Motor connected to this breaker: condition?",
        ],
        components_involved=["Circuit breakers (QF*/QM*)", "Contactors (KM*)", "Motors", "Wiring"],
    ),
    "chain": AlarmCategory(
        name="Chain / Lubrication / Tension",
        zone="Chain drive system",
        typical_causes=[
            "Chain tension out of range",
            "Lubrication system fault",
            "Chain stretched or worn",
            "Sprocket wear",
        ],
        first_checks=[
            "Chain tension: visually slack or tight?",
            "Lubrication pump running? Oil level?",
            "Any unusual noise from chain drive?",
            "Chain condition: rust, damaged links?",
        ],
        components_involved=["Chains", "Tensioners", "Lubrication pump", "Sprockets"],
    ),
}


def classify_alarm(alarm_code: str | None) -> AlarmCategory | None:
    """Classify an alarm code into a category.
    
    Uses two methods:
    1. Last two digits of the alarm code (pattern-based)
    2. Range-based zone classification
    
    Args:
        alarm_code: Alarm code like 'F3046' or None.
        
    Returns:
        AlarmCategory or None if not classifiable.
    """
    if not alarm_code:
        return None
    
    num_match = re.search(r'F(\d+)', alarm_code, re.IGNORECASE)
    if not num_match:
        return None
    
    num = int(num_match.group(1))
    last_digits = num % 100
    
    # Pattern 1: Last digits → category
    if 44 <= last_digits <= 54:
        return CATEGORIES["torque"]
    if last_digits in (1, 2, 3, 4, 5, 6) and last_digits != 0:
        # Safety/e-stop for low digit codes in the first group
        if num < 100 or (10 <= last_digits <= 16 and num >= 100):
            pass  # fall through to range check
        else:
            return CATEGORIES["safety"]
    if 11 <= last_digits <= 16:
        return CATEGORIES["door"]
    if 21 <= last_digits <= 31:
        return CATEGORIES["communication"]
    
    # Pattern 2: Range-based classification
    if num < 100:
        return CATEGORIES["safety"]
    elif 2100 <= num < 2200:
        return CATEGORIES["temperature"]
    elif 2200 <= num < 2300:
        return CATEGORIES["chain"]
    
    # Pattern 3: Keyword fallback from alarm code digits
    # Most common patterns we can't catch with digits alone
    return None


def format_alarm_info(alarm_code: str | None) -> str:
    """Format alarm category information for prompt injection.
    
    Args:
        alarm_code: Alarm code or None.
        
    Returns:
        Formatted string for the prompt, or empty string.
    """
    category = classify_alarm(alarm_code)
    if not category:
        return ""
    
    causes = "\n".join(f"  - {c}" for c in category.typical_causes)
    checks = "\n".join(f"  - {c}" for c in category.first_checks)
    components = ", ".join(category.components_involved)
    
    return (
        f"ALARM CATEGORY: {category.name}\n"
        f"Zone: {category.zone}\n"
        f"Typical causes:\n{causes}\n"
        f"Recommended first checks:\n{checks}\n"
        f"Components usually involved: {components}"
    )
