"""Drive lookup table for BKR-G-L 4000x32 motors.

Maps each motor TAG to its associated drive (VFD or Servo),
including drive type, fault code format, and brake information.

The BKR-G-L 4000x32 has:
- 14x VFD Siemens G120C (Profinet) → fault codes Fxxxx (4 digits)
- 10x Servo SEW MOVI-C MCX91A (Profinet + MOVILINK DDI) → fault codes Fxx (2 digits)
"""

# Motor TAG → (drive TAG, drive type, fault format, brake info)
DRIVE_LOOKUP: dict[str, tuple[str, str, str, str | None]] = {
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


def lookup_drive_for_motor(motor_tag: str) -> str | None:
    """Look up drive info for a motor TAG.

    Args:
        motor_tag: The motor TAG (e.g. "816M2").

    Returns:
        A compact one-liner with drive TAG, type, fault format, and brake info,
        or None if the motor TAG is not found.
    """
    info = DRIVE_LOOKUP.get(motor_tag)
    if not info:
        return None
    drive_tag, drive_type, fault_fmt, brake = info
    line = f"Motor {motor_tag} → Drive {drive_tag} ({drive_type}), fault codes: {fault_fmt}"
    if brake:
        line += f", FRENO: {brake} (verificare SEMPRE stato freno)"
    return line
