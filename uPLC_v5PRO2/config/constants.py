#==================================================================
# uPLC_v5PRO2/config/constants.py - ETI Patagonia - prof.martintorres@educ.ar
#==================================================================

# ─── Tool IDs — Condiciones ─────────────────────────────────────
NO      = "NO"
NC      = "NC"
NO_MSTR = "NO_MSTR"   # Contacto NA del Relay Maestro
NC_MSTR = "NC_MSTR"   # Contacto NC del Relay Maestro
NO_INT  = "NO_INT"    # Contacto NA con interrupcion en I1 (D2)
NC_INT  = "NC_INT"    # Contacto NC con interrupcion en I1 (D2)
ADC     = "ADC"
CMP_GT  = "CMP_GT"
CMP_LT  = "CMP_LT"
CMP_EQ  = "CMP_EQ"

# ─── Tool IDs — Salidas ─────────────────────────────────────────
COIL    = "COIL"
COIL_NC = "COIL_NC"
PWM     = "PWM"
SET_VAR = "SET_VAR"
CTR     = "CTR"      # Reset contador — va en SALIDA

# ─── Tool IDs — Modbus RS485 ────────────────────────────────────
MB_READ  = "MB_READ"
MB_WRITE = "MB_WRITE"
MB_SLAVE = "MB_SLAVE"

# ─── Tool IDs — Contadores (van en CONDICIONES) ─────────────────
CTU = "CTU"
CTD = "CTD"

# ─── Tool IDs — Temporizadores (van en CONDICIONES) ─────────────
# Su done bit T0 se usa como NO:T0 / NC:T0 en condiciones
TON  = "TON"
TOFF = "TOFF"

# ─── Tool IDs — Matemáticas (van en SALIDA) ─────────────────────
ADD = "ADD"
SUB = "SUB"
MUL = "MUL"
DIV = "DIV"
INC = "INC"
DEC = "DEC"

# ─── Tool IDs — Control avanzado (va en SALIDA) ─────────────────
PID = "PID"

# ─── Tool IDs — Función MAP (va en SALIDA) ──────────────────────
# Mapea un valor de un rango a otro: map(valor, in_min, in_max, out_min, out_max)
MAP = "MAP"

# ─── Tool IDs — Delay/Pausa (va en SALIDA) ─────────────────────
DELAY = "DELAY"

# ─── Tool IDs — Servo PWM (va en SALIDA) ────────────────────────
SERVO_PWM = "SERVO_PWM"

# ─── Tool IDs — Display LCD (va en SALIDA) ──────────────────────
DISPLAY_LCD_STD = "DISPLAY_LCD_STD"
DISPLAY_LCD_CUSTOM = "DISPLAY_LCD_CUSTOM"

# ─── Tool IDs — Motor PAP (va en SALIDA) ────────────────────────
PAP = "PAP"

# ─── Tool IDs — Comunicación Serial (va en SALIDA) ───────────────
SERIAL_TX = "SERIAL_TX"
SERIAL_RX = "SERIAL_RX"
DASHBOARD = "DASHBOARD"  # Dashboard SCADA - comunicación con PC

# ─── Tool IDs — RS485 entre uPLC (Master/Slave) ──────────────────
RS485_ADDR = "RS485_ADDR"
RS485_TX   = "RS485_TX"
RS485_RX   = "RS485_RX"

# ─── Tool IDs — Señalización luminica (OSC) ───────────────────────
SIGNAL_LAMP = "SIGNAL_LAMP"
MASTER     = "MASTER"       # Relay Maestro - habilita todo el programa

# ─── Tool IDs — Junctions duales ────────────────────────────────
OR_JCT  = "OR_JCT"
AND_JCT = "AND_JCT"
OR_A  = "OR_A"
OR_B  = "OR_B"
AND_A = "AND_A"
AND_B = "AND_B"

# ─── Conjuntos ──────────────────────────────────────────────────
CONDITION_TOOLS = {NO, NC, NO_MSTR, NC_MSTR, NO_INT, NC_INT, ADC, CMP_GT, CMP_LT, CMP_EQ,
                   OR_A, OR_B, AND_A, AND_B, MB_SLAVE,
                   CTU, CTD, TON, TOFF}

# Bloques de función que van en zona de condición y ejecutan código
FUNCTION_BLOCKS = {CTU, CTD, TON, TOFF}

OUTPUT_TOOLS = {COIL, COIL_NC, PWM, SET_VAR, MASTER,
                MB_READ, MB_WRITE,
                CTR,
                ADD, SUB, MUL, DIV, INC, DEC,
                PID, MAP,
                SERVO_PWM,
                DISPLAY_LCD_STD, DISPLAY_LCD_CUSTOM,
                DELAY, PAP,
                SERIAL_TX, SERIAL_RX,
                DASHBOARD,
                RS485_ADDR, RS485_TX, RS485_RX,
                SIGNAL_LAMP}

JUNCTION_TOPS  = {OR_A, AND_A}
JUNCTION_BOTS  = {OR_B, AND_B}
JUNCTION_TOOLS = JUNCTION_TOPS | JUNCTION_BOTS

USER_PLACEABLE_COND = {NO, NC, NO_MSTR, NC_MSTR, NO_INT, NC_INT, ADC, CMP_GT, CMP_LT, CMP_EQ,
                       MB_SLAVE, CTU, CTD, TON, TOFF}

# Herramientas que usan interrupcion (I1/D2)
INTERRUPT_TOOLS = {NO_INT, NC_INT}

# ─── Toolbox layout ─────────────────────────────────────────────
TOOLBOX_CATEGORIES = [
    ("Contactos",      [NO, NC, NO_MSTR, NC_MSTR]),
    ("Interrupciones", [NO_INT, NC_INT]),
    ("Comparadores",   [ADC, CMP_GT, CMP_LT, CMP_EQ]),
    ("Conexiones",     [OR_JCT, AND_JCT]),
    ("Salidas",        [COIL, COIL_NC, PWM, SIGNAL_LAMP, MASTER]),
    ("Temporizadores", [TON, TOFF, DELAY]),
    ("Contadores",     [CTU, CTD, CTR]),
    ("Matemáticas",    [ADD, SUB, MUL, DIV, INC, DEC, MAP]),
    ("Control PID",    [PID]),
    ("Motores PAP",    [PAP]),
    ("Servos",         [SERVO_PWM]),
    ("Display LCD",    [DISPLAY_LCD_STD, DISPLAY_LCD_CUSTOM]),
    ("Variables",      [SET_VAR]),
    ("Modbus RS485",   [MB_SLAVE, MB_READ, MB_WRITE]),
    ("Serial Comm",    [SERIAL_TX, SERIAL_RX]),
    ("RS485 uPLC",     [RS485_ADDR, RS485_TX, RS485_RX]),
    ("SCADA",       [DASHBOARD]),
]

TOOL_LABELS = {
    NO:      "Contacto NA",
    NC:      "Contacto NC",
    NO_MSTR: "Relay Maestro NA",
    NC_MSTR: "Relay Maestro NC",
    NO_INT:  "Int. NA (I1)",
    NC_INT:  "Int. NC (I1)",
    ADC:     "Entrada ADC",
    CMP_GT:  "Var > Val",
    CMP_LT:  "Var < Val",
    CMP_EQ:  "Var = Val",
    OR_JCT:  "OR  (paralelo)",
    AND_JCT: "AND (serie dual)",
    COIL:    "Bobina",
    COIL_NC: "Bobina NC",
    PWM:     "Salida PWM",
    TON:     "Timer TON",
    TOFF:    "Timer TOFF",
    SET_VAR: "Asignar Var",
    MB_SLAVE:"MB Slave Reg",
    MB_READ: "MB Read Reg",
    MB_WRITE:"MB Write Reg",
    CTU:     "Count Up",
    CTD:     "Count Down",
    CTR:     "Reset Contador",
    ADD:     "Suma  V=A+B",
    SUB:     "Resta V=A-B",
    MUL:     "Mult  V=A*B",
    DIV:     "Div   V=A/B",
    INC:     "Incremento V++",
    DEC:     "Decremento V--",
    PID:     "PID Control",
    MAP:     "Función MAP",
    SERVO_PWM: "Control Servo PWM",
    DISPLAY_LCD_STD: "Display LCD (I/O)",
    DISPLAY_LCD_CUSTOM: "Display LCD Custom",
    DELAY:     "Pausa / Delay",
    PAP:       "Motor PAP (Stepper)",
    SERIAL_TX: "Serial TX",
    SERIAL_RX: "Serial RX",
    DASHBOARD: "Dashboard SCADA",
    RS485_ADDR:"RS485 Dir. Propia",
    RS485_TX:  "RS485 TX (Master)",
    RS485_RX:  "RS485 RX (Slave)",
    SIGNAL_LAMP:"Señalización",
    MASTER:    "Relay Maestro",
}

TOOL_ICONS = {
    DASHBOARD: "",  # Canvas
}
# Los que tienen valor vacío usan canvas preview
TOOL_ICONS = {
    NO:      "In_NA.png",      # Excepción: usa PNG
    NC:      "In_NC.png",      # Excepción: usa PNG
    NO_MSTR: "",               # Canvas
    NC_MSTR: "",               # Canvas
    NO_INT:  "",               # Canvas (interrupción)
    NC_INT:  "",               # Canvas (interrupción)
    ADC:     "",               # Canvas
    CMP_GT:  "",               # Canvas
    CMP_LT:  "",               # Canvas
    CMP_EQ:  "",               # Canvas
    OR_JCT:  "",               # Canvas
    AND_JCT: "",               # Canvas
    OR_A:    "",               # Canvas
    OR_B:    "",               # Canvas
    AND_A:   "",               # Canvas
    AND_B:   "",               # Canvas
    COIL:    "Out_NA.png",     # Excepción: usa PNG
    COIL_NC: "Out_NC.png",    # Excepción: usa PNG
    PWM:     "",               # Canvas
    TON:     "",               # Canvas
    TOFF:    "",               # Canvas
    SET_VAR: "",               # Canvas
    MB_SLAVE:"",               # Canvas
    MB_READ: "",               # Canvas
    MB_WRITE:"",               # Canvas
    CTU:     "",               # Canvas
    CTD:     "",               # Canvas
    CTR:     "",               # Canvas
    ADD:     "",               # Canvas
    SUB:     "",               # Canvas
    MUL:     "",               # Canvas
    DIV:     "",               # Canvas
    INC:     "",               # Canvas
    DEC:     "",               # Canvas
    PID:     "",               # Canvas
    MAP:     "",               # Canvas
    SERVO_PWM: "",             # Canvas
    DISPLAY_LCD_STD: "",      # Canvas
    DISPLAY_LCD_CUSTOM: "",   # Canvas
    DELAY:   "",               # Canvas
    PAP:     "",               # Canvas
    SERIAL_TX: "",             # Canvas
    SERIAL_RX: "",             # Canvas
    DASHBOARD: "",            # Canvas
    RS485_ADDR:"",            # Canvas
    RS485_TX:  "",            # Canvas
    RS485_RX:  "",            # Canvas
    SIGNAL_LAMP:"",            # Canvas
    MASTER:    "",             # Canvas
}

# Bloques que usan imagen PNG en toolbox (no canvas)
TOOLS_WITH_PNG = {NO, NC, COIL, COIL_NC}

# ─── Refs válidos por herramienta ───────────────────────────────
_INPUTS   = [f"I{i}" for i in range(1, 7)]
_VINPUTS  = [f"VI{i}" for i in range(1, 7)]  # Entradas virtuales
_MEMORIES = [f"M{i}" for i in range(10)]
_TIMERS   = [f"T{i}" for i in range(10)]
_COUNTERS = [f"C{i}" for i in range(10)]
_OUTPUTS  = [f"Q{i}" for i in range(1, 8)]
_PWM_OUTPUTS = ["Q1", "Q3", "Q4", "Q7"]
_ANALOGS  = ["A0", "A1"]
_VARS     = [f"V{i}" for i in range(10)]
_MODBUS   = [f"MB{i}" for i in range(10)]

VALID_REFS = {
    NO:      _INPUTS + _VINPUTS + _MEMORIES + _TIMERS + _COUNTERS + _MODBUS + _OUTPUTS,
    NC:      _INPUTS + _VINPUTS + _MEMORIES + _TIMERS + _COUNTERS + _MODBUS + _OUTPUTS,
    NO_MSTR: _INPUTS + _VINPUTS + _MEMORIES + _TIMERS + _COUNTERS + _MODBUS + _OUTPUTS,
    NC_MSTR: _INPUTS + _VINPUTS + _MEMORIES + _TIMERS + _COUNTERS + _MODBUS + _OUTPUTS,
    ADC:     _ANALOGS,
    CMP_GT:  _VARS + _ANALOGS + _MODBUS + _COUNTERS,
    CMP_LT:  _VARS + _ANALOGS + _MODBUS + _COUNTERS,
    CMP_EQ:  _VARS + _ANALOGS + _MODBUS + _COUNTERS,
    OR_A: [], OR_B:  [],
    AND_A:[], AND_B: [],
    COIL:    _OUTPUTS + _MEMORIES,
    COIL_NC: _OUTPUTS + _MEMORIES,
    PWM:     _PWM_OUTPUTS,
    SET_VAR: _VARS + _MODBUS,
    MB_SLAVE:_MODBUS,
    MB_READ: _MODBUS,
    MB_WRITE:_MODBUS,
    TON:     _TIMERS,
    TOFF:    _TIMERS,
    CTU:     _COUNTERS,
    CTD:     _COUNTERS,
    CTR:     _COUNTERS,
    ADD:     _VARS,
    SUB:     _VARS,
    MUL:     _VARS,
    DIV:     _VARS,
    INC:     _VARS,
    DEC:     _VARS,
    PID:     _VARS,
    MAP:     _VARS,
    SERVO_PWM: _PWM_OUTPUTS + _VARS + _ANALOGS,
    DISPLAY_LCD_STD:    [],
    DISPLAY_LCD_CUSTOM:  [],
    RS485_ADDR: [],
    RS485_TX:   _VARS + _MEMORIES + _OUTPUTS,
    RS485_RX:   _OUTPUTS + _VARS + _INPUTS + _MEMORIES + _COUNTERS + _ANALOGS,
    SIGNAL_LAMP: _OUTPUTS + _MEMORIES,
    MASTER: [],
}

# VALUE_OPTIONS: solo listas de selección rápida
# Los diálogos avanzados usan campos de texto libre
_SLAVE_IDS = [str(i) for i in range(1, 11)]

VALUE_OPTIONS = {
    # Comparadores: lista de variables + "manual" para campo libre
    CMP_GT:  _VARS + _ANALOGS + _MODBUS + _COUNTERS,
    CMP_LT:  _VARS + _ANALOGS + _MODBUS + _COUNTERS,
    CMP_EQ:  _VARS + _ANALOGS + _MODBUS + _COUNTERS,
    # PWM: lista de variables
    PWM:     _VARS + _ANALOGS + _MODBUS,
    # SET_VAR: lista de variables
    SET_VAR: _VARS + _ANALOGS + _MODBUS,
    # Modbus
    MB_SLAVE:_MODBUS,
    MB_READ: _SLAVE_IDS,
    MB_WRITE:_SLAVE_IDS,
}

# ─── Geometría del canvas ───────────────────────────────────────
CELL_W       = 88
CELL_H       = 72
MAX_COND     = 6
COMMENT_H    = 24
RAIL_X       = 20
LEFT_MARGIN  = 52
OUTPUT_X_OFF = 18
OUTPUT_W     = 88
TOP_MARGIN   = 20
RUNG_GAP     = 32
ADD_BTN_H    = 36

RIGHT_RAIL_X = LEFT_MARGIN + MAX_COND * CELL_W + OUTPUT_X_OFF + OUTPUT_W + 14
CANVAS_W     = RIGHT_RAIL_X + 30

# ─── Colores ────────────────────────────────────────────────────
C_RAIL       = (45,  45,  160)
C_WIRE       = (20,  20,  20)
C_GRID       = (200, 210, 230)
C_NO_BORDER  = (30,  30,  180)
C_NC_BORDER  = (160, 20,  20)
C_ADC_BORDER = (0,   120, 0)
C_CMP_BORDER = (160, 80,  0)
C_COIL_BG    = (230, 230, 255)
C_COIL_BD    = (30,  30,  180)
C_TON_BG     = (220, 255, 220)
C_TON_BD     = (0,   140, 0)
C_TOFF_BG    = (220, 255, 240)
C_TOFF_BD    = (0,   120, 80)
C_PWM_BG     = (255, 220, 220)
C_PWM_BD     = (160, 0,   0)
C_VAR_BG     = (245, 220, 255)
C_VAR_BD     = (120, 0,   140)
C_MB_BG      = (255, 245, 220)
C_MB_BD      = (180, 100, 0)
C_SELECTED   = (255, 30,  30)
C_COMMENT    = (245, 248, 235)
C_EMPTY_CELL = (235, 238, 245)
C_ADDBTN_BG  = (230, 240, 255)
C_CTU_BG     = (210, 235, 255)
C_CTU_BD     = (0,   80,  180)
C_CTD_BG     = (255, 230, 210)
C_CTD_BD     = (160, 70,  0)
C_CTR_BG     = (235, 210, 255)
C_CTR_BD     = (110, 0,   150)
C_MATH_BG    = (210, 255, 215)
C_MATH_BD    = (0,   120, 40)
C_PID_BG     = (255, 215, 215)
C_PID_BD     = (160, 0,   0)
C_MOTOR_BG   = (255, 200, 100)
C_MOTOR_BD   = (180, 80,  0)
C_SERVO_BG   = (200, 220, 255)
C_SERVO_BD   = (0,   80,  180)
C_DISPLAY_BG = (255, 255, 180)
C_DISPLAY_BD = (160, 160, 0)
C_MAP_BG     = (230, 220, 255)
C_MAP_BD     = (100, 0,   180)
C_DELAY_BG   = (255, 230, 230)
C_DELAY_BD   = (180, 80, 80)
C_PAP_BG     = (255, 220, 180)
C_PAP_BD     = (180, 100, 0)
C_INT_BG     = (255, 180, 180)
C_INT_BD     = (180, 0,   0)
C_SERIAL_TX_BG = (180, 255, 200)
C_SERIAL_TX_BD = (0,   140, 80)
C_SERIAL_RX_BG = (200, 220, 255)
C_SERIAL_RX_BD = (0,   80,  180)
C_DASHBOARD_BG = (100, 150, 255)
C_DASHBOARD_BD = (0,   50,  150)
C_RS485_ADDR_BG = (220, 220, 200)
C_RS485_ADDR_BD = (100, 100, 0)
C_RS485_TX_BG  = (180, 200, 220)
C_RS485_TX_BD  = (0,   60,  120)
C_RS485_RX_BG  = (220, 200, 180)
C_RS485_RX_BD  = (120, 60,  0)
C_MASTER_BG    = (180, 210, 255)
C_MASTER_BD    = (0,   70,  180)
C_SIGNAL_BG    = (255, 200, 100)
C_SIGNAL_BD    = (200, 100, 0)
