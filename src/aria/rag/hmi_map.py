"""Static HMI navigation map for BKR-G-L 4000x32.

Provides the LLM with knowledge of HMI screen structure so it can guide
operators to the right page, button, or popup without guessing.
"""

HMI_MAP = {
    "machine_groups": {
        "Forno": {
            "description": "Main oven section — heating zones, conveyor, temperature control",
            "hmi_pages": {
                "Main": "Overview of oven status, zone temperatures, conveyor speed",
                "Alarms": "Active and historical alarm list with codes and timestamps",
                "Settings": "Temperature setpoints, conveyor speed, cycle parameters",
                "Recipes": "Stored production recipes (temperature profiles, times)",
                "Burners": "Individual burner status, flame detection, gas pressure",
                "Temperatures": "All zone temperatures with trend graphs",
            },
            "commands": ["Auto", "Manual", "Start", "Stop", "Reset"],
            "motor_popups": True,
            "access_request": "Doors on both sides of oven",
        },
        "Enfornador": {
            "description": "Loader section — transfers product into the oven",
            "hmi_pages": {
                "Main": "Loader status, position, cycle state",
                "Alarms": "Active and historical alarm list",
                "Settings": "Speed, position, timing parameters",
                "Manual": "Manual control of individual axes and motors",
            },
            "commands": ["Auto", "Manual", "Start", "Stop", "Reset", "Jog"],
            "motor_popups": True,
            "access_request": "Door near loader entrance",
        },
        "Desenfornador": {
            "description": "Unloader section — transfers product out of the oven",
            "hmi_pages": {
                "Main": "Unloader status, position, cycle state",
                "Alarms": "Active and historical alarm list",
                "Settings": "Speed, position, timing parameters",
                "Manual": "Manual control of individual axes and motors",
            },
            "commands": ["Auto", "Manual", "Start", "Stop", "Reset", "Jog"],
            "motor_popups": True,
            "access_request": "Door near unloader exit",
        },
    },
    "common_navigation": {
        "Motor Pop-Up": (
            "Click on any motor icon on the HMI to open its popup. "
            "Shows: status (running/stopped/fault), current, speed, "
            "manual start/stop buttons, inverter fault code if applicable."
        ),
        "Alarm Screen": (
            "Press the alarm bell icon (top bar) from any page. "
            "Shows active alarms sorted by time. "
            "Each alarm: code, description, timestamp, acknowledgment button."
        ),
        "Access Request": (
            "Physical button near each machine door. "
            "Press to request safe access. Flashing = securing. "
            "Steady = safe to open. On HMI: shows access status per zone."
        ),
        "Mode Selection": (
            "Top of main page: AUTO / MANUAL / SETUP selector. "
            "AUTO = production. MANUAL = individual motor control. "
            "SETUP = parameter access (password protected)."
        ),
    },
}


def format_hmi_info(alarm_code: str | None, zone: str | None = None) -> str:
    """Format relevant HMI navigation info for prompt injection.
    
    Only includes HMI info relevant to the current alarm zone,
    keeping the prompt lean.
    
    Args:
        alarm_code: Alarm code or None.
        zone: Machine zone name or None.
        
    Returns:
        Formatted HMI guidance string, or empty string.
    """
    if not alarm_code and not zone:
        return ""
    
    # Determine which machine group is relevant
    relevant_group = None
    if zone:
        zone_lower = zone.lower()
        # Check desenfornador BEFORE enfornador (substring match issue)
        if "desenfornador" in zone_lower or "unloader" in zone_lower:
            relevant_group = "Desenfornador"
        elif "enfornador" in zone_lower or "loader" in zone_lower:
            relevant_group = "Enfornador"
        elif "forno" in zone_lower or "oven" in zone_lower or "burner" in zone_lower or "temperature" in zone_lower or "chain" in zone_lower:
            relevant_group = "Forno"
    
    if not relevant_group and alarm_code:
        # Guess from alarm code range
        import re
        num_match = re.search(r'F(\d+)', alarm_code, re.IGNORECASE)
        if num_match:
            num = int(num_match.group(1))
            if num < 100:
                relevant_group = None  # General safety, no specific group
            elif 1000 <= num < 1200:
                relevant_group = "Enfornador"
            elif 2000 <= num < 3000:
                relevant_group = "Forno"
            elif 3000 <= num < 3200:
                relevant_group = "Desenfornador"
    
    parts = []
    
    if relevant_group and relevant_group in HMI_MAP["machine_groups"]:
        group = HMI_MAP["machine_groups"][relevant_group]
        pages = ", ".join(f"{name} ({desc})" for name, desc in group["hmi_pages"].items())
        commands = ", ".join(group["commands"])
        parts.append(
            f"HMI NAVIGATION — {relevant_group}:\n"
            f"  Pages: {pages}\n"
            f"  Commands: {commands}\n"
            f"  Motor pop-ups: {'Yes — click any motor icon' if group['motor_popups'] else 'No'}\n"
            f"  Access Request: {group['access_request']}"
        )
    
    # Always include common navigation tips
    parts.append(
        "HMI COMMON:\n"
        f"  {HMI_MAP['common_navigation']['Alarm Screen']}\n"
        f"  {HMI_MAP['common_navigation']['Motor Pop-Up']}\n"
        f"  {HMI_MAP['common_navigation']['Access Request']}"
    )
    
    return "\n".join(parts)
