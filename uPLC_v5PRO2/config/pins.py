#==================================================================
# uPLC_v5PRO2/config/pins.py - ETI Patagonia - prof.martintorres@educ.ar
#==================================================================

NANO_PRO = "NANO_PRO"
VALID_HW_PROFILES = {NANO_PRO}


_PIN_MAPS = {
    NANO_PRO: {
        "DIGITAL_INPUTS": {
            "I1": 2,
            "I2": 13,
            "I3": 14,
            "I4": 15,
            "I5": 16,
            "I6": 17,
        },
        "DIGITAL_OUTPUTS": {
            "Q1": 3,
            "Q2": 4,
            "Q3": 5,
            "Q4": 6,
            "Q5": 7,
            "Q6": 8,
            "Q7": 9,
        },
        "PWM_OUTPUTS": {"Q1", "Q3", "Q4", "Q7"},
        "RS485_PINS": {"RX": 10, "TX": 11, "DE": 12},
        "ANALOG_INPUTS": {"A0": "A6", "A1": "A7"},
    },
}


def normalize_profile(profile: str) -> str:
    if profile in VALID_HW_PROFILES:
        return profile
    return NANO_PRO


def get_pin_maps(profile: str):
    key = normalize_profile(profile)
    return _PIN_MAPS[key]


DIGITAL_INPUTS = _PIN_MAPS[NANO_PRO]["DIGITAL_INPUTS"]
DIGITAL_OUTPUTS = _PIN_MAPS[NANO_PRO]["DIGITAL_OUTPUTS"]
PWM_OUTPUTS = _PIN_MAPS[NANO_PRO]["PWM_OUTPUTS"]
RS485_PINS = _PIN_MAPS[NANO_PRO]["RS485_PINS"]
ANALOG_INPUTS = _PIN_MAPS[NANO_PRO]["ANALOG_INPUTS"]
