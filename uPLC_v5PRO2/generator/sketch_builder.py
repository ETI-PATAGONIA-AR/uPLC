#==================================================================
# uPLC_v5PRO2/generator/sketch_builder.py - ETI Patagonia - prof.martintorres@educ.ar
#==================================================================

from config.constants import (
    NO, NC, NO_MSTR, NC_MSTR, NO_INT, NC_INT, ADC, CMP_GT, CMP_LT, CMP_EQ,
    COIL, COIL_NC, PWM, SET_VAR,
    AND_A, AND_B, OR_A, OR_B, JUNCTION_TOOLS,
    MASTER,
    MB_READ, MB_WRITE, MB_SLAVE,
    CTU, CTD, CTR,
    TON, TOFF,
    ADD, SUB, MUL, DIV, INC, DEC,
    PID, MAP,
    SERVO_PWM,
    DISPLAY_LCD_STD, DISPLAY_LCD_CUSTOM,
    DELAY, PAP,
    SERIAL_TX, SERIAL_RX,
    DASHBOARD,
    RS485_ADDR, RS485_TX, RS485_RX,
    SIGNAL_LAMP,
    FUNCTION_BLOCKS,
    MAX_COND,
)
from config.pins import (
    NANO_PRO,
    get_pin_maps,
    normalize_profile,
)


def _counter_lhs(r):
    if r and r.startswith("C") and r[1:].isdigit():
        return f"_C{r[1:]}_count"
    return r


def _rung_has_master_contacts(rung):
    for b in rung.branches:
        for c in b.cells:
            if c.tool in (NO_MSTR, NC_MSTR):
                return True
    return False


def _cond_expr(cell):
    tool, ref, val = cell.tool, cell.ref, cell.value

    if not tool or tool in JUNCTION_TOOLS:
        return None
    if not ref and tool not in FUNCTION_BLOCKS:
        return None

    if tool == NO:
        if ref.startswith("T") and ref[1:].isdigit():
            return f"_T{ref[1:]}_done"
        if ref.startswith("C") and ref[1:].isdigit():
            return f"_C{ref[1:]}_done"
        return ref

    if tool == NC:
        if ref.startswith("T") and ref[1:].isdigit():
            return f"(!_T{ref[1:]}_done)"
        if ref.startswith("C") and ref[1:].isdigit():
            return f"(!_C{ref[1:]}_done)"
        return f"(!{ref})"

    if tool == NO_MSTR:
        return "_master"

    if tool == NC_MSTR:
        return "(!_master)"

    if tool == NO_INT:
        return "_int_triggered"

    if tool == NC_INT:
        return "(!_int_triggered)"

    if tool == ADC:
        return f"({ref} > 0)"

    if tool == CMP_GT:
        lhs = _counter_lhs(ref)
        rhs = _counter_lhs(val) if val else "0"
        return f"({lhs} > {rhs})"

    if tool == CMP_LT:
        lhs = _counter_lhs(ref)
        rhs = _counter_lhs(val) if val else "255"
        return f"({lhs} < {rhs})"

    if tool == CMP_EQ:
        lhs = _counter_lhs(ref)
        rhs = _counter_lhs(val) if val else "0"
        return f"({lhs} == {rhs})"

    if tool == MB_SLAVE:
        rhs = val if val else "0"
        return f"({ref} == {rhs})"

    if tool in (CTU, CTD):
        n = ref[1:] if ref else "0"
        parts = val.split(",") if val else []
        done_state = parts[1].strip().upper() if len(parts) > 1 else "TRUE"
        if done_state == "FALSE":
            return f"(!_C{n}_done)"
        return f"_C{n}_done"

    if tool in (TON, TOFF):
        n = ref[1:] if ref else "0"
        return f"_T{n}_done"

    if tool == CTR:
        return "true"

    return None


def _junction_op(rung, bi):
    if bi + 1 >= len(rung.branches):
        return "||"
    br_a = rung.branches[bi]
    br_b = rung.branches[bi + 1]
    for col in range(MAX_COND):
        ta = br_a.cells[col].tool
        tb = br_b.cells[col].tool
        if ta == AND_A and tb == AND_B:
            return "&&"
        if ta == OR_A and tb == OR_B:
            return "||"
    return "||"


def _build_rung_expr(rung):
    branch_exprs = []
    for branch in rung.branches:
        parts = []
        fb_found = False
        fb_ref   = None
        for cell in branch.cells:
            if cell.is_empty() or cell.tool in JUNCTION_TOOLS:
                continue
            if cell.tool in FUNCTION_BLOCKS:
                fb_found = True
                fb_ref   = cell.ref
                expr = _cond_expr(cell)
                if expr:
                    if not fb_found or not parts:
                        parts = [expr]
                    else:
                        parts.append(expr)
                continue
            if fb_found:
                if cell.tool in (NO, NC) and cell.ref == fb_ref:
                    continue
                expr = _cond_expr(cell)
                if expr:
                    parts.append(expr)
        if not fb_found:
            parts = []
            for cell in branch.cells:
                if cell.is_empty() or cell.tool in JUNCTION_TOOLS:
                    continue
                expr = _cond_expr(cell)
                if expr:
                    parts.append(expr)
        branch_exprs.append("(" + " && ".join(parts) + ")" if parts else None)

    valid = [(i, e) for i, e in enumerate(branch_exprs) if e is not None]
    if not valid:
        return "false"
    if len(valid) == 1:
        return valid[0][1]
    result = valid[0][1]
    for k in range(1, len(valid)):
        prev_bi = valid[k - 1][0]
        expr    = valid[k][1]
        op      = _junction_op(rung, prev_bi)
        result  = f"({result} {op} {expr})"
    return result


def _build_precond_expr(rung):
    branch_exprs = []
    for branch in rung.branches:
        parts = []
        for cell in branch.cells:
            if cell.is_empty() or cell.tool in JUNCTION_TOOLS:
                continue
            if cell.tool in FUNCTION_BLOCKS:
                break
            expr = _cond_expr(cell)
            if expr:
                parts.append(expr)
        branch_exprs.append("(" + " && ".join(parts) + ")" if parts else None)

    valid = [(i, e) for i, e in enumerate(branch_exprs) if e is not None]
    if not valid:
        return "true"
    if len(valid) == 1:
        return valid[0][1]
    result = valid[0][1]
    for k in range(1, len(valid)):
        prev_bi = valid[k - 1][0]
        expr    = valid[k][1]
        op      = _junction_op(rung, prev_bi)
        result  = f"({result} {op} {expr})"
    return result


def _rung_has_function_blocks(rung):
    for branch in rung.branches:
        for cell in branch.cells:
            if cell.tool in FUNCTION_BLOCKS:
                return True
    return False


def _build_rung_code(rung, rv):
    lines = []
    for branch in rung.branches:
        for cell in branch.cells:
            if cell.tool not in FUNCTION_BLOCKS or not cell.ref:
                continue
            n   = cell.ref[1:]
            raw = cell.value if cell.value else "100"

            if cell.tool in (CTU, CTD):
                parts  = raw.split(",")
                preset_raw = parts[0].strip()
                is_var = preset_raw.startswith("V") and len(preset_raw) == 2 and preset_raw[1:].isdigit()

                if cell.tool == CTU:
                    lines += [
                        f"  // CTU:{cell.ref}  Preset={preset_raw}",
                        f"  if ({rv}_cond && !_C{n}_prev && !_C{n}_done) {{",
                        f"    if ((millis() - _C{n}_debounce) >= 20UL) {{",
                        f"      _C{n}_count++;",
                        f"      uint16_t _limit = {preset_raw if is_var else preset_raw};",
                        f"      if (_C{n}_count >= _limit) _C{n}_done = true;",
                        f"      _C{n}_debounce = millis();",
                        f"    }}",
                        f"  }}",
                        f"  _C{n}_prev = {rv}_cond;",
                    ]
                else:
                    lines += [
                        f"  // CTD:{cell.ref}  Desde={preset_raw} hasta 0",
                        f"  if ({rv}_cond && !_C{n}_prev && !_C{n}_done) {{",
                        f"    if ((millis() - _C{n}_debounce) >= 20UL) {{",
                        f"      uint16_t _limit = {preset_raw if is_var else preset_raw};",
                        f"      if (!_C{n}_loaded) {{",
                        f"        _C{n}_count = _limit;",
                        f"        _C{n}_loaded = true;",
                        f"      }}",
                        f"      if (_C{n}_count > 0) _C{n}_count--;",
                        f"      if (_C{n}_count == 0) {{",
                        f"        _C{n}_done = true;",
                        f"        _C{n}_loaded = false;",
                        f"      }}",
                        f"      _C{n}_debounce = millis();",
                        f"    }}",
                        f"  }}",
                        f"  _C{n}_prev = {rv}_cond;",
                    ]

            elif cell.tool == TON:
                is_var = raw.startswith("V") and len(raw) == 2 and raw[1:].isdigit()
                if is_var:
                    lines += [
                        f"  // TON:{cell.ref}  Variable={raw}ms",
                        f"  if ({rv}_cond) {{",
                        f"    if (_T{n}_start == 0) _T{n}_start = millis();",
                        f"    _T{n}_done = (millis() - _T{n}_start >= {raw}UL);",
                        f"  }} else {{",
                        f"    _T{n}_start = 0;",
                        f"    _T{n}_done = false;",
                        f"  }}",
                    ]
                else:
                    preset = raw if raw.isdigit() else "1000"
                    lines += [
                        f"  // TON:{cell.ref}  {preset}ms",
                        f"  if ({rv}_cond) {{",
                        f"    if (_T{n}_start == 0) _T{n}_start = millis();",
                        f"    _T{n}_done = (millis() - _T{n}_start >= {preset}UL);",
                        f"  }} else {{",
                        f"    _T{n}_start = 0;",
                        f"    _T{n}_done = false;",
                        f"  }}",
                    ]

            elif cell.tool == TOFF:
                is_var = raw.startswith("V") and len(raw) == 2 and raw[1:].isdigit()
                if is_var:
                    lines += [
                        f"  // TOFF:{cell.ref}  Variable={raw}ms",
                        f"  if ({rv}_cond) {{",
                        f"    _T{n}_done = true;",
                        f"    _T{n}_prev_in = true;",
                        f"  }} else if (_T{n}_prev_in) {{",
                        f"    _T{n}_prev_in = false;",
                        f"    _T{n}_off_t = millis();",
                        f"  }} else {{",
                        f"    _T{n}_done = (millis() - _T{n}_off_t < {raw}UL);",
                        f"  }}",
                    ]
                else:
                    preset = raw if raw.isdigit() else "1000"
                    lines += [
                        f"  // TOFF:{cell.ref}  {preset}ms",
                        f"  if ({rv}_cond) {{",
                        f"    _T{n}_done = true;",
                        f"    _T{n}_prev_in = true;",
                        f"  }} else if (_T{n}_prev_in) {{",
                        f"    _T{n}_prev_in = false;",
                        f"    _T{n}_off_t = millis();",
                        f"  }} else {{",
                        f"    _T{n}_done = (millis() - _T{n}_off_t < {preset}UL);",
                        f"  }}",
                    ]
    return lines


def _find_adc_source(rung):
    for branch in rung.branches:
        for cell in branch.cells:
            if cell.tool == ADC and cell.ref:
                return cell.ref
    return None


def _collect_timers(model):
    timers = {}
    for rung in model.rungs:
        for branch in rung.branches:
            for cell in branch.cells:
                if cell.tool in (TON, TOFF) and cell.ref:
                    if cell.ref not in timers:
                        timers[cell.ref] = {
                            "type":   cell.tool,
                            "preset": cell.value if cell.value else "1000",
                        }
    return timers


def _collect_counters(model):
    counters = {}
    for rung in model.rungs:
        for branch in rung.branches:
            for cell in branch.cells:
                if cell.tool in (CTU, CTD) and cell.ref:
                    if cell.ref not in counters:
                        raw    = cell.value if cell.value else "100"
                        preset = raw.split(",")[0].strip()
                        if not preset.isdigit():
                            preset = "100"
                        counters[cell.ref] = {"type": cell.tool, "preset": preset}
                if cell.tool in (NO, NC) and cell.ref:
                    r = cell.ref
                    if r.startswith("C") and r[1:].isdigit() and r not in counters:
                        counters[r] = {"type": CTU, "preset": "100"}
                if cell.tool in (CMP_GT, CMP_LT, CMP_EQ):
                    for r in [cell.ref, cell.value]:
                        if r and r.startswith("C") and r[1:].isdigit() and r not in counters:
                            counters[r] = {"type": CTU, "preset": "100"}
        out = rung.output
        if out.tool == CTR and out.ref and out.ref not in counters:
            counters[out.ref] = {"type": CTU, "preset": "100"}
    return counters


def _collect_slave_ids(model):
    used = set()
    for rung in model.rungs:
        out = rung.output
        if out.tool in (MB_READ, MB_WRITE) and out.value:
            try:
                sid = int(out.value)
                if 1 <= sid <= 10:
                    used.add(sid)
            except Exception:
                pass
    return used


def _get_modbus_object_name(slave_id):
    return "modbus" if int(slave_id) == 1 else f"modbus_slave{slave_id}"


def _parse_lcd_refresh(value):
    if not value:
        return "250"
    raw = value.strip()
    if raw.startswith("@REF="):
        raw = raw[5:].strip()
    if "|" in raw:
        parts = raw.split("|")
        if len(parts) >= 5 and parts[4].startswith("@REF="):
            raw = parts[4][5:].strip()
    if raw.startswith("V") and len(raw) == 2 and raw[1:].isdigit():
        return raw
    if raw.isdigit():
        v = int(raw)
        if v < 100:
            v = 100
        if v > 10000:
            v = 10000
        return str(v)
    return "250"


def _collect_servo_configs(model):
    """Recolecta configuraciones de todos los SERVO_PWM usados."""
    servos = []
    pwm_outputs = {"Q1", "Q3", "Q4", "Q7"}
    for idx, rung in enumerate(model.rungs):
        out = rung.output
        if out.tool == SERVO_PWM:
            servo_pin = out.ref if out.ref in pwm_outputs else "Q1"
            source = "A0"
            min_deg = "0"
            max_deg = "180"
            auto_map = True
            
            if out.value:
                parts = out.value.split(",")
                if len(parts) >= 1 and parts[0].strip().replace("-","").isdigit():
                    min_deg = parts[0].strip()
                if len(parts) >= 2 and parts[1].strip().replace("-","").isdigit():
                    max_deg = parts[1].strip()
                if len(parts) >= 3 and parts[2].strip():
                    source = parts[2].strip()
                if len(parts) >= 4:
                    auto_map = parts[3].strip().lower() != "raw"
            
            servos.append({
                "idx": idx,
                "pin": servo_pin,
                "source": source,
                "min_deg": min_deg,
                "max_deg": max_deg,
                "auto_map": auto_map,
            })
    return servos


def _collect_pap_configs(model, digital_outputs):
    """Recolecta configuraciones de todos los PAP usados."""
    pappers = []
    for idx, rung in enumerate(model.rungs):
        out = rung.output
        if out.tool == PAP and out.value:
            parts = out.value.split(",")
            if len(parts) >= 5:
                ena_ref = parts[0].strip()
                dir_ref = parts[1].strip()
                steps_type = parts[2].strip()
                steps_val = parts[3].strip()
                speed_us = parts[4].strip() if len(parts) > 4 and parts[4].isdigit() else "500"
                dir_out = parts[5].strip() if len(parts) >= 6 and parts[5].strip() in digital_outputs else "Q2"
                step_out = parts[6].strip() if len(parts) >= 7 and parts[6].strip() in digital_outputs else "Q6"
                
                pappers.append({
                    "idx": idx,
                    "ena": ena_ref,
                    "dir": dir_ref,
                    "steps_type": steps_type,
                    "steps_val": steps_val,
                    "speed": speed_us,
                    "dir_out": dir_out,
                    "step_out": step_out,
                })
    return pappers


def build_sketch(model) -> str:
    hw_profile = normalize_profile(getattr(model, "hardware_profile", NANO_PRO))
    pin_map = get_pin_maps(hw_profile)
    DIGITAL_INPUTS = pin_map["DIGITAL_INPUTS"]
    DIGITAL_OUTPUTS = pin_map["DIGITAL_OUTPUTS"]
    ANALOG_INPUTS = pin_map["ANALOG_INPUTS"]
    RS485_PINS = pin_map["RS485_PINS"]
    PWM_OUTPUTS = pin_map["PWM_OUTPUTS"]
    output_names = list(DIGITAL_OUTPUTS.keys())
    input_names = list(DIGITAL_INPUTS.keys())

    used_timers   = _collect_timers(model)
    used_counters = _collect_counters(model)
    used_slaves   = _collect_slave_ids(model)
    uses_pid      = any(r.output.tool == PID for r in model.rungs)
    uses_map      = any(r.output.tool == MAP for r in model.rungs)
    
    servo_configs = _collect_servo_configs(model)
    pap_configs = _collect_pap_configs(model, DIGITAL_OUTPUTS)
    
    uses_servo    = len(servo_configs) > 0
    uses_lcd_std    = any(r.output.tool == DISPLAY_LCD_STD for r in model.rungs)
    uses_lcd_custom = any(r.output.tool == DISPLAY_LCD_CUSTOM for r in model.rungs)
    uses_lcd = uses_lcd_std or uses_lcd_custom
    
    has_master = any(r.output.tool == MASTER for r in model.rungs)
    
    pap_used_outputs = set()
    uses_analog = False
    uses_pwm_outputs = set()
    
    for cfg in pap_configs:
        pap_used_outputs.add(cfg["dir_out"])
        pap_used_outputs.add(cfg["step_out"])
    
    for rung in model.rungs:
        out = rung.output
        if out.tool == PWM:
            if out.ref in PWM_OUTPUTS:
                uses_pwm_outputs.add(out.ref)
        if out.tool == SERVO_PWM:
            servo_pin = out.ref if out.ref in PWM_OUTPUTS else None
            if servo_pin:
                uses_pwm_outputs.add(servo_pin)
    
    for rung in model.rungs:
        for branch in rung.branches:
            for cell in branch.cells:
                if cell.tool == ADC:
                    uses_analog = True
                    break
                if cell.tool in (SERVO_PWM, MAP):
                    uses_analog = True
                    break
            if uses_analog:
                break
    
    for rung in model.rungs:
        out = rung.output
        if out.tool in (SERVO_PWM, MAP, PWM):
            if out.value and (out.value.startswith('A') or any(v in out.value for v in ['A0', 'A1'])):
                uses_analog = True
    
    uses_interrupt = False
    for rung in model.rungs:
        for branch in rung.branches:
            for cell in branch.cells:
                if cell.tool in (NO_INT, NC_INT):
                    uses_interrupt = True
                    break
            if uses_interrupt:
                break
    
    serial_tx_configs = []
    serial_rx_configs = []
    serial_baud = 9600
    uses_serial = False
    
    for rung in model.rungs:
        out = rung.output
        if out.tool == SERIAL_TX:
            uses_serial = True
            parts = out.value.split("|") if out.value else []
            baud = int(parts[0]) if parts and parts[0].isdigit() else 9600
            serial_baud = baud
            refresh_type = parts[1] if len(parts) > 1 else "const"
            refresh_val = parts[2] if len(parts) > 2 else "500"
            refresh_var = parts[3] if len(parts) > 3 else "V0"
            tags = parts[4].split(",") if len(parts) > 4 and parts[4] else []
            serial_tx_configs.append({
                "refresh_type": refresh_type,
                "refresh_val": refresh_val,
                "refresh_var": refresh_var,
                "tags": [t for t in tags if t],
            })
        elif out.tool == SERIAL_RX:
            uses_serial = True
            parts = out.value.split("|") if out.value else []
            baud = int(parts[0]) if parts and parts[0].isdigit() else 9600
            serial_baud = baud
            targets = parts[1].split(",") if len(parts) > 1 and parts[1] else []
            serial_rx_configs.append({
                "targets": [t for t in targets if t],
            })
    
    # Detectar si hay bloque DASHBOARD en algún rung
    uses_dashboard = any(r.output.tool == DASHBOARD for r in model.rungs)
    uses_serial = uses_serial or uses_dashboard

    rs485_addr = None
    rs485_tx_configs = []
    rs485_rx_configs = []
    for rung in model.rungs:
        out = rung.output
        if out.tool == RS485_ADDR:
            rs485_addr = out.value if out.value else "00 (Master)"
        elif out.tool == RS485_TX:
            parts = out.value.split(",") if out.value else []
            rs485_tx_configs.append({
                "addr": parts[0] if len(parts) > 0 else "01",
                "tag": parts[1].upper() if len(parts) > 1 and parts[1] else "A",
                "dest": parts[2] if len(parts) > 2 else "V0",
            })
        elif out.tool == RS485_RX:
            parts = out.value.split(",") if out.value else []
            mapping = {}
            for p in parts:
                if "=" in p:
                    tag, var = p.split("=", 1)
                    mapping[tag.strip().upper()] = var.strip()
            rs485_rx_configs.append({"mapping": mapping})
    uses_rs485 = bool(rs485_addr is not None and len(rs485_tx_configs) + len(rs485_rx_configs) > 0)
    rs485_is_master = rs485_addr and "00" in rs485_addr if rs485_addr else True
    rs485_my_addr = 0 if rs485_is_master else int(rs485_addr[:2]) if rs485_addr else 0
    rs485_rx_mapped_tags = []
    rs485_rx_mapping = {}
    for cfg in rs485_rx_configs:
        for tag, var in cfg["mapping"].items():
            if tag not in rs485_rx_mapped_tags:
                rs485_rx_mapped_tags.append(tag)
                rs485_rx_mapping[tag] = var

    signal_lamp_configs = {}
    for rung in model.rungs:
        out = rung.output
        if out.tool == SIGNAL_LAMP and out.ref:
            parts = out.value.split(",") if out.value else []
            on_time = int(parts[0]) if len(parts) > 0 and parts[0].isdigit() else 500
            off_time = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 500
            signal_lamp_configs[out.ref] = {"on": on_time, "off": off_time}
    uses_signal_lamp = bool(signal_lamp_configs)

    lines = []

    lines += [
        "// ================================================================",
        "// uPLCv5PRO — Sketch generado automáticamente",
        "// ETI Patagonia - prof.martintorres@educ.ar",
        f"// Proyecto: {model.project_name}",
        f"// Hardware profile: {hw_profile}",
        "// ================================================================",
        "",
        "// HARDWARE: Arduino NANO 328P",
        "// Entradas/Salidas mapeadas por perfil activo",
        "// Analógicas→ A0=A6  A1=A7  (resolución 10 bits, mapeada a 0-255)",
        "// RS485     → RX=D10(RO) TX=D11(DI) DE/RE=D12 (Modbus RTU)",
        "",
        "#include <Wire.h>",
    ]
    if uses_lcd:
        lines += [
            "#include <LiquidCrystal_I2C.h>",
            "// Display LCD→ I2C en A4(SDA) y A5(SCL) - Dirección 0x27",
            "LiquidCrystal_I2C lcd(0x27, 20, 4);",
            "",
        ]
    
    # Serial USB nativo - comunicación con PC (DASHBOARD)
    if uses_serial:
        if not used_slaves:
            lines += [
                "// Serial USB nativo - comunicación con PC (DASHBOARD)",
                "#define serialComm Serial",
                "",
            ]
        else:
            lines += [
                "#include <SoftwareSerial.h>",
                f"// Serial RS485: RX=D11, TX=D10 @ {serial_baud} baud",
                f"SoftwareSerial serialComm(11, 10);  // RX, TX",
                "",
            ]
    
    lines += [
        "",
        "// ======= CONFIGURACIÓN AUTOMÁTICA =======",
        "#define USE_ANALOG" if uses_analog else "// #define USE_ANALOG  // No usado",
    ]
    
    for pwm_out in PWM_OUTPUTS:
        if pwm_out in uses_pwm_outputs:
            lines.append(f"#define USE_PWM_{pwm_out.replace('Q', 'Q')}")
        else:
            lines.append(f"// #define USE_PWM_{pwm_out.replace('Q', 'Q')}  // No usado")
    
    if uses_interrupt:
        lines.append("#define USE_INTERRUPT")
    else:
        lines.append("// #define USE_INTERRUPT  // No usado")
    
    if uses_lcd:
        lines.append("#define USE_LCD")
    if uses_servo:
        lines.append("#define USE_SERVO")
    if uses_rs485:
        lines.append(f"#define RS485_MY_ADDR {rs485_my_addr}")
    
    lines.append("")
    
    if uses_servo:
        lines.append("#include <Servo.h>")
    if used_slaves:
        lines += ["#include <SoftwareSerial.h>", "#include <ModbusMaster.h>"]
    if used_slaves:
        lines += [
            f"SoftwareSerial rs485Serial({RS485_PINS['RX']}, {RS485_PINS['TX']});",
            f"#define RS485_DE_PIN {RS485_PINS['DE']}",
            "",
        ]
        for sid in sorted(used_slaves):
            lines.append(f"ModbusMaster {_get_modbus_object_name(sid)};")
        lines.append("")

    if uses_rs485 and not used_slaves:
        lines += ["#include <SoftwareSerial.h>"]
    if uses_rs485 and not used_slaves:
        lines += [
            f"SoftwareSerial rs485Serial({RS485_PINS['RX']}, {RS485_PINS['TX']});",
            f"#define RS485_DE_PIN {RS485_PINS['DE']}",
            "",
        ]

    if uses_interrupt:
        lines += [
            "",
            "// === Variables de Interrupcion (I1/D2 = INT0) ===",
            "#ifdef USE_INTERRUPT",
            "volatile bool _int_triggered = false;",
            "volatile bool _int_state = false;",
            "bool _int_handled = false;",
            "#endif",
            "",
        ]

    lines += [
        "// === Timing de actualización UI ===",
        "unsigned long _lcd_last_update = 0;",
        "unsigned long _dashboard_last_tx = 0;",
        "",
        "// === Bits de Memoria (M0..M9) ===",
        "bool " + ", ".join(f"M{i} = false" for i in range(10)) + ";",
        "",
        "// === Variables (V0..V9) ===",
        "uint16_t " + ", ".join(f"V{i} = 0" for i in range(10)) + ";",
        "",
        "// === Registros Modbus (MB0..MB9) ===",
        "uint16_t " + ", ".join(f"MB{i} = 0" for i in range(10)) + ";",
        "",
        "// === Entradas Digitales (reales) ===",
        "uint8_t I1=0, I2=0, I3=0, I4=0, I5=0, I6=0;",
        "",
        "// === Salidas Digitales ===",
        "uint8_t " + ", ".join(f"{q}=0" for q in output_names) + ";",
        "",
        "// === Override desde Dashboard (SCADA) ===",
        "uint8_t " + ", ".join(f"O{q[1]}=0" for q in output_names) + ";",
        "uint8_t OP1=0, OP3=0, OP4=0, OP7=0;",
        "",
        "// === Entradas Virtuales (desde Dashboard) ===",
        "uint8_t " + ", ".join(f"VI{i}=0" for i in range(1, 7)) + ";",
    ]

    if used_timers:
        lines.append("// === Temporizadores ===")
        for ref, info in used_timers.items():
            n = ref[1:]
            lines += [f"unsigned long _T{n}_start = 0;", f"bool _T{n}_done = false;"]
            if info["type"] == TOFF:
                lines += [f"bool _T{n}_prev_in = false;", f"unsigned long _T{n}_off_t = 0;"]
        lines.append("")

    if used_counters:
        lines.append("// === Contadores ===")
        for ref, info in used_counters.items():
            n      = ref[1:]
            preset = info["preset"]
            ctype  = info["type"]
            init   = "0" if ctype == CTU else preset
            lines += [
                f"uint16_t _C{n}_count = {init};",
                f"uint16_t _C{n}_preset = {preset};",
                f"bool _C{n}_done = false;",
                f"bool _C{n}_prev = false;",
                f"bool _C{n}_loaded = false;",
                f"unsigned long _C{n}_debounce = 0;",
            ]
        lines.append("")

    if uses_pid:
        lines += [
            "// === Variables PID ===",
            "float _pid_integral = 0.0;",
            "float _pid_prev_error = 0.0;",
            "unsigned long _pid_prev_time = 0;",
            "",
        ]

    if uses_serial:
        lines += [
            "// === Variables Serial ===",
            "unsigned long _serial_last_tx = 0;",
            "unsigned long _serial_check = 0;",
            "char _serial_buf[64];",
            "uint8_t _serial_buf_pos = 0;",
            "",
        ]

    if uses_rs485:
        lines += [
            "// === Variables RS485 ===",
            "unsigned long _rs485_last_tx = 0;",
            "unsigned long _rs485_check = 0;",
            "char _rs485_buf[64];",
            "uint8_t _rs485_buf_pos = 0;",
            "bool _rs485_reply_pending = false;",
            "char _rs485_pending_tag = 'A';",
            "unsigned long _rs485_pending_start = 0;",
            "uint16_t _rs485_rx_val = 0;",
            "bool _rs485_is_processing = false;",
            "",
        ]

    if uses_signal_lamp:
        lines.append("// === Variables Señalización (parpadeo) ===")
        for ref in sorted(signal_lamp_configs):
            lines += [
                f"bool _sig_{ref}_active = false;",
                f"unsigned long _sig_{ref}_last_toggle = 0;",
                f"bool _sig_{ref}_state = false;",
                f"uint16_t _sig_{ref}_on_ms = 500;",
                f"uint16_t _sig_{ref}_off_ms = 500;",
            ]
        lines.append("")

    if uses_servo:
        lines.append("// === Variables Servo (multiples) ===")
        for cfg in servo_configs:
            pin_name = f"servo_{cfg['pin']}"
            lines.append(f"Servo {pin_name};")
        lines.append("")

    if used_slaves:
        lines += [
            "void preTransmission()  { digitalWrite(RS485_DE_PIN, HIGH); }",
            "void postTransmission() { digitalWrite(RS485_DE_PIN, LOW);  }",
            "",
        ]

    if has_master:
        lines.append("bool _master = true;   // ← Relay Maestro (MASTER)")
    
    if uses_lcd_custom or uses_dashboard:
        lines.append("String _lcd_line[4];   // Buffer de lineas LCD para Dashboard")
    
    if uses_interrupt:
        lines += [
            "// === ISR: Rutina de Servicio de Interrupcion (I1/D2 = INT0) ===",
            "void _int_ISR() {",
            "  _int_triggered = true;",
            "  _int_state = digitalRead(2);  // Capturar estado de I1",
            "}",
            "",
        ]

    lines += ["void setup() {", "  Serial.begin(9600);", ""]
    if uses_lcd:
        lines += ["  lcd.init();", "  lcd.backlight();", "  lcd.clear();", ""]
    if used_slaves:
        lines += [
            "  pinMode(RS485_DE_PIN, OUTPUT);",
            "  digitalWrite(RS485_DE_PIN, LOW);",
            "  rs485Serial.begin(9600);",
            "",
        ]
        for sid in sorted(used_slaves):
            obj = _get_modbus_object_name(sid)
            lines += [
                f"  {obj}.begin({sid}, rs485Serial);",
                f"  {obj}.preTransmission(preTransmission);",
                f"  {obj}.postTransmission(postTransmission);",
            ]
        lines.append("")
    if uses_serial:
        lines += [
            f"  serialComm.begin({serial_baud});",
            "",
        ]
    if uses_rs485 and not used_slaves:
        lines += [
            "  pinMode(RS485_DE_PIN, OUTPUT);",
            "  digitalWrite(RS485_DE_PIN, LOW);",
            "  rs485Serial.begin(9600);",
            "",
        ]
    lines.append("  // Entradas digitales")
    for name, pin in DIGITAL_INPUTS.items():
        lines.append(f"  pinMode({pin}, INPUT);  // {name}")
    lines.append("")
    if uses_interrupt:
        int_pin = DIGITAL_INPUTS.get("I1", 2)
        lines += [
            "  // === Habilitar interrupcion en I1 (D2 = INT0) ===",
            f"  attachInterrupt(digitalPinToInterrupt({int_pin}), _int_ISR, CHANGE);",
            "  interrupts();",
            "",
        ]
    lines.append("  // Salidas digitales")
    for name, pin in DIGITAL_OUTPUTS.items():
        lines.append(f"  pinMode({pin}, OUTPUT); // {name}")
    
    # Configurar timers para misma frecuencia en todas las salidas PWM/Servo
    if uses_servo:
        lines.append("")
        lines.append("  // === Configurar timers para Servo (50 Hz) ===")
        lines.append("  TCCR0A = 0x83; TCCR0B = 0x05;  // Timer 0: 50 Hz para Q3, Q4")
        lines.append("  TCCR1A = 0x83; TCCR1B = 0x05;  // Timer 1: 50 Hz para Q7")
        lines.append("  TCCR2A = 0x83; TCCR2B = 0x05;  // Timer 2: 50 Hz para Q1")
    elif uses_pwm_outputs:
        lines.append("")
        lines.append("  // === Normalizar timers para misma frecuencia (~244 Hz) ===")
        lines.append("  TCCR0A = 0x83; TCCR0B = 0x04;  // Timer 0: prescaler 256 -> ~244 Hz (Q3, Q4)")
        lines.append("  TCCR1A = 0x83; TCCR1B = 0x04;  // Timer 1: prescaler 256 -> ~244 Hz (Q7)")
        lines.append("  TCCR2A = 0x83; TCCR2B = 0x04;  // Timer 2: prescaler 256 -> ~244 Hz (Q1)")
    
    if uses_pid:
        lines.append("")
        lines.append("  _pid_prev_time = millis();")
    if uses_servo:
        lines.append("")
        lines.append("  // === Setup Servos (multiples) ===")
        for cfg in servo_configs:
            pin_name = f"servo_{cfg['pin']}"
            pin_num = DIGITAL_OUTPUTS[cfg['pin']]
            lines.append(f"  {pin_name}.attach({pin_num});  // {cfg['pin']} en D{pin_num}")
    lines += ["}", ""]

    lines += ["void loop() {", ""]
    has_pwm_reset = False
    for pwm_out in PWM_OUTPUTS:
        if pwm_out in uses_pwm_outputs:
            if not has_pwm_reset:
                lines.append("  // === Resetear salidas PWM ===")
                has_pwm_reset = True
            lines.append(f"  #ifdef USE_PWM_{pwm_out}")
            lines.append(f"    {pwm_out} = 0;  // Reset PWM")
            lines.append("  #endif")
    if has_pwm_reset:
        lines.append("")
        
    lines.append("  // === Leer Entradas Digitales + Aplicar VI Override ===")
    for name, pin in DIGITAL_INPUTS.items():
        n = name[1:]
        vi_name = f"VI{n}"
        lines.append(f"  {name} = digitalRead({pin}) || {vi_name}; // D{pin} OR override")
    lines.append("")
    
    if uses_interrupt:
        lines += [
            "#ifdef USE_INTERRUPT",
            "  // === Procesar interrupcion (sioccurrio) ===",
            "  if (_int_triggered && !_int_handled) {",
            "    _int_handled = true;",
            "    unsigned long _int_time = millis();",
        ]
        if uses_lcd:
            lines += [
            "    // Mostrar mensaje de interrupcion en LCD",
            "    lcd.clear();",
            "    lcd.setCursor(0, 0);",
            "    lcd.print(\">>> INTERRUPCION <<<\");",
            "    lcd.setCursor(0, 1);",
            "    lcd.print(\"Detectada en I1\");",
            "    lcd.setCursor(0, 2);",
            "    lcd.print(\"Time: \");",
            "    lcd.print(_int_time);",
            "    lcd.setCursor(0, 3);",
            "    lcd.print(_int_state ? \"HIGH\" : \"LOW \");",
            "    _lcd_last_update = _int_time;",
        ]
        else:
            lines += [
            "    // Sin LCD - usar Serial para debug",
            "    Serial.println(\">>> INTERRUPCION <<<\");",
            "    Serial.print(\"Time: \");",
            "    Serial.println(_int_time);",
            "    Serial.print(\"I1 State: \");",
            "    Serial.println(_int_state ? \"HIGH\" : \"LOW\");",
        ]
        lines.append("  }")
        lines.append("  // Resetear flag si no hay interrupcion activa")
        lines.append("  if (!_int_triggered) _int_handled = false;")
        lines.append("#endif")
        lines.append("")
    
    lines.append("#ifdef USE_ANALOG")
    lines.append("  // === Leer Entradas Analógicas (mapeadas 0-255) ===")
    lines.append("  uint8_t A0 = (uint8_t)map(analogRead(A6), 0, 1023, 0, 255);")
    lines.append("  uint8_t A1 = (uint8_t)map(analogRead(A7), 0, 1023, 0, 255);")
    lines.append("#endif")
    lines.append("")
    lines += ["", "  // === Lógica Ladder ===", ""]

    pap_idx_map = {}
    for i, cfg in enumerate(pap_configs):
        pap_idx_map[cfg['idx']] = i

    for idx, rung in enumerate(model.rungs):
        label = rung.comment if rung.comment else f"Rung {idx + 1}"
        rv = f"_r{idx}"
        out = rung.output
        is_master = (out.tool == MASTER)
        is_display = out.tool in (DISPLAY_LCD_STD, DISPLAY_LCD_CUSTOM)
        needs_guard = has_master and not is_master and not is_display and not _rung_has_master_contacts(rung)

        lines.append(f"  // [{idx + 1}] {label}")

        if needs_guard:
            lines.append("  if (_master) {")

        if _rung_has_function_blocks(rung):
            precond = _build_precond_expr(rung)
            lines.append(f"  bool {rv}_cond = {precond};")
            lines += _build_rung_code(rung, rv)
            lines.append(f"  bool {rv} = {_build_rung_expr(rung)};")
        else:
            lines.append(f"  bool {rv} = {_build_rung_expr(rung)};")

        if out.is_empty():
            pass

        elif out.tool == COIL:
            lines.append(f"  {out.ref} = {rv};")

        elif out.tool == COIL_NC:
            lines.append(f"  {out.ref} = (!{rv});")

        elif out.tool == MASTER:
            lines.append(f"  // Relay Maestro: se evalua en el loop principal")
            lines.append(f"  _master = {rv};")

        elif out.tool == PWM:
            target = out.ref if out.ref in DIGITAL_OUTPUTS else "Q1"
            if target not in DIGITAL_OUTPUTS:
                target = output_names[0]
            val = out.value or _find_adc_source(rung) or "255"
            lines.append(f"  if ({rv}) {target} = (uint8_t)({val});")

        elif out.tool == SET_VAR:
            ref = out.ref if out.ref else "V0"
            val = out.value if out.value else (_find_adc_source(rung) or "0")
            lines.append(f"  if ({rv}) {ref} = ({val});")

        elif out.tool == MB_READ:
            reg = out.ref if out.ref else "MB0"
            sid = out.value if out.value else "1"
            obj = _get_modbus_object_name(sid)
            lines += [
                f"  if ({rv}) {{",
                f"    uint8_t _mbr = {obj}.readHoldingRegisters(0, 1);",
                f"    if (_mbr == {obj}.ku8MBSuccess) {reg} = {obj}.getResponseBuffer(0);",
                f"  }}",
            ]

        elif out.tool == MB_WRITE:
            src = out.ref if out.ref else "MB0"
            sid = out.value if out.value else "1"
            obj = _get_modbus_object_name(sid)
            lines.append(f"  if ({rv}) {obj}.writeSingleRegister(0, {src});")

        elif out.tool == CTR:
            n = out.ref[1:] if out.ref else "0"
            lines += [
                f"  // CTR:{out.ref}  Reset",
                f"  if ({rv}) {{",
                f"    _C{n}_count = 0;",
                f"    _C{n}_done = false;",
                f"    _C{n}_loaded = false;",
                f"    _C{n}_debounce = 0;",
                f"  }}",
            ]

        elif out.tool == ADD:
            dest = out.ref if out.ref else "V0"
            expr = out.value if out.value else "0+0"
            lines.append(f"  if ({rv}) {dest} = ({expr});")

        elif out.tool == SUB:
            dest = out.ref if out.ref else "V0"
            expr = out.value if out.value else "0-0"
            lines.append(f"  if ({rv}) {dest} = ({expr});")

        elif out.tool == MUL:
            dest = out.ref if out.ref else "V0"
            expr = out.value if out.value else "0*0"
            lines.append(f"  if ({rv}) {dest} = ({expr});")

        elif out.tool == DIV:
            dest = out.ref if out.ref else "V0"
            if out.value and "/" in out.value:
                a, b = out.value.split("/", 1)
                a, b = a.strip(), b.strip()
            else:
                a, b = "0", "1"
            lines.append(f"  if ({rv} && ({b}) != 0) {dest} = ({a}) / ({b});")

        elif out.tool == INC:
            dest = out.ref if out.ref else "V0"
            step = out.value if out.value else "1"
            lines += [
                f"  static bool _inc_{dest}_prev = false;",
                f"  if ({rv} && !_inc_{dest}_prev) {dest} += ({step});",
                f"  _inc_{dest}_prev = {rv};",
            ]

        elif out.tool == DEC:
            dest = out.ref if out.ref else "V0"
            step = out.value if out.value else "1"
            lines += [
                f"  static bool _dec_{dest}_prev = false;",
                f"  if ({rv} && !_dec_{dest}_prev && (uint16_t){dest} >= ({step})) {dest} -= ({step});",
                f"  _dec_{dest}_prev = {rv};",
            ]

        elif out.tool == PID:
            dest   = out.ref if out.ref else "V0"
            params = {}
            if out.value:
                for p in out.value.split(","):
                    if "=" in p:
                        k, v = p.split("=", 1)
                        params[k.strip()] = v.strip()
            sp = params.get("SP", "128")
            pv = params.get("PV", "A0")
            kp = params.get("Kp", "2.0")
            ki = params.get("Ki", "0.5")
            kd = params.get("Kd", "0.1")
            lines += [
                f"  if ({rv}) {{",
                f"    unsigned long _now = millis();",
                f"    float _dt = (_now - _pid_prev_time) / 1000.0f;",
                f"    if (_dt > 0.1f) _dt = 0.1f;",
                f"    if (_dt > 0) {{",
                f"      float _err = (float)({sp}) - (float)({pv});",
                f"      _pid_integral += _err * _dt;",
                f"      if (_pid_integral > 255.0f) _pid_integral = 255.0f;",
                f"      if (_pid_integral < -255.0f) _pid_integral = -255.0f;",
                f"      float _der = (_err - _pid_prev_error) / _dt;",
                f"      float _out = {kp}*_err + {ki}*_pid_integral + {kd}*_der;",
                f"      if (_out < 0) _out = 0; if (_out > 255) _out = 255;",
                f"      {dest} = (uint16_t)_out;",
                f"      _pid_prev_error = _err; _pid_prev_time = _now;",
                f"    }}",
                f"  }} else {{ _pid_integral=0; _pid_prev_error=0; _pid_prev_time=millis(); }}",
            ]

        elif out.tool == MAP:
            dest = out.ref if out.ref else "V0"
            params = {"src": "A0", "in_min": "0", "in_max": "255", "out_min": "0", "out_max": "180"}
            if out.value:
                for p in out.value.split(","):
                    if "=" in p:
                        k, v = p.split("=", 1)
                        params[k.strip()] = v.strip()
            src = params.get("src", "A0")
            in_min = params.get("in_min", "0")
            in_max = params.get("in_max", "255")
            out_min = params.get("out_min", "0")
            out_max = params.get("out_max", "180")
            lines += [
                f"  if ({rv}) {{",
                f"    {dest} = map({src}, {in_min}, {in_max}, {out_min}, {out_max});",
                f"  }}",
            ]

        elif out.tool == SERVO_PWM:
            pin_name = f"servo_{out.ref}" if out.ref in PWM_OUTPUTS else "servo_Q1"
            source = "A0"
            min_deg = "0"
            max_deg = "180"
            auto_map = True
            if out.value:
                parts = out.value.split(",")
                if len(parts) >= 3 and parts[2].strip():
                    source = parts[2].strip()
                if len(parts) >= 1 and parts[0].strip().replace("-","").isdigit():
                    min_deg = parts[0].strip()
                if len(parts) >= 2 and parts[1].strip().replace("-","").isdigit():
                    max_deg = parts[1].strip()
                if len(parts) >= 4:
                    auto_map = parts[3].strip().lower() != "raw"
            
            is_var_v = source.startswith("V") and len(source) == 2 and source[1:].isdigit()
            
            if auto_map and not is_var_v:
                lines += [
                    f"  // Control Servo en {out.ref} (map 0-255 → {min_deg}-{max_deg}°)",
                    f"  if ({rv}) {{",
                    f"    int _servo_deg = map({source}, 0, 255, {min_deg}, {max_deg});",
                    f"    {pin_name}.write(_servo_deg);",
                    f"    {out.ref} = (uint8_t)map(_servo_deg, 0, 180, 0, 255);",
                    f"  }}",
                ]
            else:
                lines += [
                    f"  // Control Servo en {out.ref} (valor directo en grados)",
                    f"  if ({rv}) {{",
                    f"    int _servo_deg = constrain({source}, {min_deg}, {max_deg});",
                    f"    {pin_name}.write(_servo_deg);",
                    f"    {out.ref} = (uint8_t)map(_servo_deg, 0, 180, 0, 255);",
                    f"  }}",
                ]

        elif out.tool == SERIAL_TX:
            parts = out.value.split("|") if out.value else []
            tags = parts[4].split(",") if len(parts) > 4 and parts[4] else []
            refresh_type = parts[1] if len(parts) > 1 else "const"
            refresh_val = parts[2] if len(parts) > 2 else "500"
            refresh_var = parts[3] if len(parts) > 3 else "V0"
            
            if tags:
                lines.append("  // === Serial TX (enviar datos) ===")
                if refresh_type == "var":
                    lines.append(f"  if ({rv} && (millis() - _serial_last_tx >= (unsigned long){refresh_var})) {{")
                else:
                    lines.append(f"  if ({rv} && (millis() - _serial_last_tx >= {refresh_val})) {{")
                
                for i, tag in enumerate(tags):
                    if not tag:
                        continue
                    sep = "," if i > 0 else ""
                    if tag.startswith("V") and len(tag) == 2:
                        lines.append(f'    serialComm.print("{sep}{tag}="); serialComm.print({tag});')
                    elif tag.startswith("M") and len(tag) == 2:
                        lines.append(f'    serialComm.print("{sep}{tag}="); serialComm.print({tag} ? 1 : 0);')
                    elif tag.startswith("I") and len(tag) == 2:
                        lines.append(f'    serialComm.print("{sep}{tag}="); serialComm.print({tag} ? 1 : 0);')
                    elif tag.startswith("Q") and len(tag) == 2:
                        lines.append(f'    serialComm.print("{sep}{tag}="); serialComm.print({tag} ? 1 : 0);')
                    elif tag.startswith("C") and len(tag) == 2:
                        n = tag[1]
                        lines.append(f'    serialComm.print("{sep}{tag}="); serialComm.print(_C{n}_count);')
                    elif tag in ("A0", "A1"):
                        lines.append(f'    serialComm.print("{sep}{tag}="); serialComm.print({tag});')
                lines.append("    serialComm.println();")
                lines.append("    _serial_last_tx = millis();")
                lines.append("  }")

        elif out.tool == SERIAL_RX:
            parts = out.value.split("|") if out.value else []
            targets = parts[1].split(",") if len(parts) > 1 and parts[1] else []
            
            rx_code = [
                "  // === Serial RX (recibir datos) - Timer 10ms ===",
                "  if (millis() - _serial_check >= 10) {",
                "    while (serialComm.available()) {",
                "      char c = serialComm.read();",
                "      if (c == '\\n') {",
                "        _serial_buf[_serial_buf_pos] = '\\0';",
                "        char* tok = strtok(_serial_buf, \",\");",
                "        while (tok) {",
                "          char* eq = strchr(tok, '=');",
                "          if (eq) {",
                "            *eq = '\\0';",
                "            char* name = tok;",
                "            int val = atoi(eq + 1);",
                "            if (name[0] == 'V' && strlen(name) == 2) {",
                "              int vn = name[1] - '0';",
                "              if (vn >= 0 && vn <= 9) {",
                "                switch(vn) {",
                "                  case 0: V0 = val; break;",
                "                  case 1: V1 = val; break;",
                "                  case 2: V2 = val; break;",
                "                  case 3: V3 = val; break;",
                "                  case 4: V4 = val; break;",
                "                  case 5: V5 = val; break;",
                "                  case 6: V6 = val; break;",
                "                  case 7: V7 = val; break;",
                "                  case 8: V8 = val; break;",
                "                  case 9: V9 = val; break;",
                "                }",
                "              }",
                "            }",
                "            else if (name[0] == 'M' && strlen(name) == 2) {",
                "              int mn = name[1] - '0';",
                "              if (mn >= 0 && mn <= 9) {",
                "                switch(mn) {",
                "                  case 0: M0 = val ? true : false; break;",
                "                  case 1: M1 = val ? true : false; break;",
                "                  case 2: M2 = val ? true : false; break;",
                "                  case 3: M3 = val ? true : false; break;",
                "                  case 4: M4 = val ? true : false; break;",
                "                  case 5: M5 = val ? true : false; break;",
                "                  case 6: M6 = val ? true : false; break;",
                "                  case 7: M7 = val ? true : false; break;",
                "                  case 8: M8 = val ? true : false; break;",
                "                  case 9: M9 = val ? true : false; break;",
                "                }",
                "              }",
                "            }",
                "            else if (name[0] == 'Q' && strlen(name) == 2) {",
                "              int qn = name[1] - '0';",
                "              if (qn >= 1 && qn <= 7) {",
                "                switch(qn) {",
                "                  case 1: Q1 = val ? 1 : 0; break;",
                "                  case 2: Q2 = val ? 1 : 0; break;",
                "                  case 3: Q3 = val ? 1 : 0; break;",
                "                  case 4: Q4 = val ? 1 : 0; break;",
                "                  case 5: Q5 = val ? 1 : 0; break;",
                "                  case 6: Q6 = val ? 1 : 0; break;",
                "                  case 7: Q7 = val ? 1 : 0; break;",
                "                }",
                "              }",
                "            }",
                "          }",
                "          tok = strtok(NULL, \",\");",
                "        }",
                "        _serial_buf_pos = 0;",
                "      } else if (_serial_buf_pos < 63) {",
                "        _serial_buf[_serial_buf_pos++] = c;",
                "      }",
                "    }",
                "    _serial_check = millis();",
                "  }",
            ]
            lines += rx_code

        elif out.tool == DASHBOARD:
            lines.append("  // === DASHBOARD SCADA: Enviar estado completo cada 100ms ===")
            lines.append("  if (millis() - _dashboard_last_tx >= 100) {")
            lines.append("    _dashboard_last_tx = millis();")
            lines.append("    // Entradas digitales")
            lines.append('    serialComm.print("IN:D0="); serialComm.print(I1 ? 1 : 0);')
            lines.append('    serialComm.print(",D1="); serialComm.print(I2 ? 1 : 0);')
            lines.append('    serialComm.print(",D2="); serialComm.print(I3 ? 1 : 0);')
            lines.append('    serialComm.print(",D3="); serialComm.print(I4 ? 1 : 0);')
            lines.append('    serialComm.print(",D4="); serialComm.print(I5 ? 1 : 0);')
            lines.append('    serialComm.print(",D5="); serialComm.print(I6 ? 1 : 0);')
            for i, q in enumerate(output_names):
                sep = "|OUT:" if i == 0 else ","
                lines.append(f'    serialComm.print("{sep}{q}="); serialComm.print({q} > 0 ? 1 : 0);')
            lines.append('    serialComm.print("|ANA:A0="); serialComm.print(analogRead(A6));')
            lines.append('    serialComm.print(",A1="); serialComm.print(analogRead(A7));')
            lines.append('    serialComm.print("|PWM:P0="); serialComm.print(Q1);')
            lines.append('    serialComm.print(",P1="); serialComm.print(Q3);')
            lines.append('    serialComm.print(",P2="); serialComm.print(Q4);')
            lines.append('    serialComm.print(",P3="); serialComm.print(Q7);')
            if uses_lcd_custom:
                lines.append('    serialComm.print("|LCD:0="); serialComm.print(_lcd_line[0]);')
                lines.append('    serialComm.print(",1="); serialComm.print(_lcd_line[1]);')
                lines.append('    serialComm.print(",2="); serialComm.print(_lcd_line[2]);')
                lines.append('    serialComm.print(",3="); serialComm.print(_lcd_line[3]);')
            lines.append('    serialComm.println("");')
            lines.append("  }")
            lines.append("")
            lines.append("  // === DASHBOARD: Recibir comandos del SCADA ===")
            lines.append("  if (serialComm.available()) {")
            lines.append("    char c = serialComm.read();")
            lines.append("    if (c == '\\n') {")
            lines.append("      if (_serial_buf_pos > 0) {")
            lines.append("        _serial_buf[_serial_buf_pos] = 0;")
            lines.append("        if (strncmp(_serial_buf, \"SET:\", 4) == 0) {")
            lines.append("          char* p = &_serial_buf[4];")
            lines.append("          char* eq = strchr(p, '=');")
            lines.append("          if (eq) { *eq = 0; eq++;")
            lines.append("            int val = atoi(eq);")
            lines.append("            if (!strcmp(p, \"Q1\")) O1 = val;")
            lines.append("            else if (!strcmp(p, \"Q2\")) O2 = val;")
            lines.append("            else if (!strcmp(p, \"Q3\")) O3 = val;")
            lines.append("            else if (!strcmp(p, \"Q4\")) O4 = val;")
            lines.append("            else if (!strcmp(p, \"Q5\")) O5 = val;")
            lines.append("            else if (!strcmp(p, \"Q6\")) O6 = val;")
            lines.append("            else if (!strcmp(p, \"Q7\")) O7 = val;")
            lines.append("          }")
            lines.append("        } else if (strncmp(_serial_buf, \"PWM:\", 4) == 0) {")
            lines.append("          char* p = &_serial_buf[4];")
            lines.append("          char* eq = strchr(p, '=');")
            lines.append("          if (eq) { *eq = 0; eq++;")
            lines.append("            int ch = atoi(p);")
            lines.append("            int val = atoi(eq);")
            lines.append("            if (ch == 0) OP1 = val;")
            lines.append("            else if (ch == 1) OP3 = val;")
            lines.append("            else if (ch == 2) OP4 = val;")
            lines.append("            else if (ch == 3) OP7 = val;")
            lines.append("          }")
            lines.append("        } else if (strncmp(_serial_buf, \"FORCE:\", 6) == 0) {")
            lines.append("          char* p = &_serial_buf[6];")
            lines.append("          char* eq = strchr(p, '=');")
            lines.append("          if (eq) { *eq = 0; eq++;")
            lines.append("            int val = atoi(eq);")
            lines.append("            if (!strcmp(p, \"I1\")) VI1 = val;")
            lines.append("            else if (!strcmp(p, \"I2\")) VI2 = val;")
            lines.append("            else if (!strcmp(p, \"I3\")) VI3 = val;")
            lines.append("            else if (!strcmp(p, \"I4\")) VI4 = val;")
            lines.append("            else if (!strcmp(p, \"I5\")) VI5 = val;")
            lines.append("            else if (!strcmp(p, \"I6\")) VI6 = val;")
            lines.append("          }")
            lines.append("        }")
            lines.append("        _serial_buf_pos = 0;")
            lines.append("      }")
            lines.append("    } else if (_serial_buf_pos < 63) {")
            lines.append("      _serial_buf[_serial_buf_pos++] = c;")
            lines.append("    }")
            lines.append("  }")

        elif out.tool == RS485_TX:
            parts = out.value.split(",") if out.value else []
            _addr = parts[0] if len(parts) > 0 else "01"
            _tag  = parts[1].upper() if len(parts) > 1 and parts[1] else "A"
            _dest = parts[2] if len(parts) > 2 else "V0"
            _dest_type = _dest[0]
            _dest_num  = int(_dest[1]) if _dest[1:].isdigit() else 0
            lines += [
                f"  // === RS485 TX: solicitar @{_addr}{_tag} → {_dest} ===",
                f"  if ({rv} && RS485_MY_ADDR == 0 && !_rs485_reply_pending) {{",
                f"    rs485Serial.print('@');",
                f"    rs485Serial.print(\"{_addr}\");",
                f"    rs485Serial.println('{_tag}');",
                f"    _rs485_reply_pending = true;",
                f"    _rs485_pending_tag = '{_tag}';",
                f"    _rs485_pending_start = millis();",
                f"    _rs485_buf_pos = 0;",
                f"  }}",
            ]
            if _dest_type == 'V':
                lines += [
                    f"  if (_rs485_reply_pending && _rs485_pending_tag == '{_tag}' && _rs485_is_processing) {{",
                    f"    V{_dest_num} = _rs485_rx_val;",
                    f"    _rs485_reply_pending = false;",
                    f"    _rs485_is_processing = false;",
                    f"  }}",
                ]
            elif _dest_type == 'M':
                lines.append(f"  if (_rs485_reply_pending && _rs485_pending_tag == '{_tag}' && _rs485_is_processing) {{ M{_dest_num} = _rs485_rx_val > 0; _rs485_reply_pending = false; _rs485_is_processing = false; }}")
            elif _dest_type == 'Q':
                lines.append(f"  if (_rs485_reply_pending && _rs485_pending_tag == '{_tag}' && _rs485_is_processing) {{ switch({_dest_num}) {{ case 1: Q1 = _rs485_rx_val > 0 ? 1 : 0; break; case 2: Q2 = _rs485_rx_val > 0 ? 1 : 0; break; case 3: Q3 = _rs485_rx_val > 0 ? 1 : 0; break; case 4: Q4 = _rs485_rx_val > 0 ? 1 : 0; break; case 5: Q5 = _rs485_rx_val > 0 ? 1 : 0; break; case 6: Q6 = _rs485_rx_val > 0 ? 1 : 0; break; }} _rs485_reply_pending = false; _rs485_is_processing = false; }}")

        elif out.tool == DISPLAY_LCD_CUSTOM:
            line_parts = ["", "", "", ""]
            refresh_ms = _parse_lcd_refresh(out.value)
            if out.value:
                parts = out.value.split("|")
                for i, part in enumerate(parts[:4]):
                    if part.strip():
                        formatted = part.strip()
                        for var in ["V0","V1","V2","V3","V4","V5","V6","V7","V8","V9"]:
                            formatted = formatted.replace(f"{{{var}}}", f"\"+String({var})+\"")
                        formatted = formatted.replace("{A0}", "\"+String(A0)+\"")
                        formatted = formatted.replace("{A1}", "\"+String(A1)+\"")
                        for m in ["M0","M1","M2","M3","M4","M5","M6","M7","M8","M9"]:
                            formatted = formatted.replace(f"{{{m}}}", f"\"+String({m})+\"")
                        for q in ["Q1","Q2","Q3","Q4","Q5","Q6","Q7"]:
                            formatted = formatted.replace(f"{{{q}}}", f"\"+String({q})+\"")
                        for ix in ["I1","I2","I3","I4","I5","I6"]:
                            formatted = formatted.replace(f"{{{ix}}}", f"\"+String({ix})+\"")
                        for c in ["C0","C1","C2","C3","C4","C5","C6","C7","C8","C9"]:
                            formatted = formatted.replace(f"{{{c}}}", f"\"+String(_C{c[1:]}_count)+\"")
                        line_parts[i] = formatted
            
            lines += [
                f"  // Display LCD Personalizado",
                f"  static unsigned long _lcd_last_update{idx} = 0;",
                f"  if ({rv} && (millis() - _lcd_last_update{idx} >= (unsigned long)({refresh_ms}))) {{",
                f"    _lcd_last_update{idx} = millis();",
                f"    lcd.clear();",
            ]
            if line_parts[0]:
                lines.append(f"    _lcd_line[0] = \"{line_parts[0]}\";")
                lines.append(f"    lcd.setCursor(0, 0);")
                lines.append(f"    lcd.print(\"{line_parts[0]}\");")
            if line_parts[1]:
                lines.append(f"    _lcd_line[1] = \"{line_parts[1]}\";")
                lines.append(f"    lcd.setCursor(0, 1);")
                lines.append(f"    lcd.print(\"{line_parts[1]}\");")
            if line_parts[2]:
                lines.append(f"    _lcd_line[2] = \"{line_parts[2]}\";")
                lines.append(f"    lcd.setCursor(0, 2);")
                lines.append(f"    lcd.print(\"{line_parts[2]}\");")
            if line_parts[3]:
                lines.append(f"    _lcd_line[3] = \"{line_parts[3]}\";")
                lines.append(f"    lcd.setCursor(0, 3);")
                lines.append(f"    lcd.print(\"{line_parts[3]}\");")
            lines.append("  }")

        elif out.tool == SIGNAL_LAMP:
            ref = out.ref if out.ref else "Q1"
            if ref in signal_lamp_configs:
                cfg = signal_lamp_configs[ref]
                on_ms = cfg["on"]
                off_ms = cfg["off"]
                lines += [
                    f"  // === Señalización {ref} (parpadeo) ===",
                    f"  if ({rv}) {{",
                    f"    if (!_sig_{ref}_active) {{",
                    f"      _sig_{ref}_active = true;",
                    f"      _sig_{ref}_on_ms = {on_ms};",
                    f"      _sig_{ref}_off_ms = {off_ms};",
                    f"      _sig_{ref}_last_toggle = millis();",
                    f"      _sig_{ref}_state = true;",
                    f"    }}",
                    f"  }} else {{",
                    f"    if (_sig_{ref}_active) {{",
                    f"      {ref} = 0;",
                    f"      _sig_{ref}_active = false;",
                    f"    }}",
                    f"  }}",
                ]

        elif out.tool == DELAY:
            delay_val = out.value if out.value else "100"
            lines += [
                f"  // Pausa / Delay - NO BLOQUEANTE",
                f"  static bool _delay{idx}_done = true;",
                f"  static unsigned long _delay{idx}_start = 0;",
                f"  if ({rv} && _delay{idx}_done) {{",
                f"    _delay{idx}_start = millis();",
                f"    _delay{idx}_done = false;",
                f"  }}",
                f"  if (!_delay{idx}_done && (millis() - _delay{idx}_start >= {delay_val}UL)) {{",
                f"    _delay{idx}_done = true;",
                f"  }}",
            ]

        elif out.tool == PAP:
            if idx not in pap_idx_map:
                if needs_guard:
                    lines.append("  }")
                continue
            cfg = pap_configs[pap_idx_map[idx]]
            pfx = f"_pap{cfg['idx']}"
            
            lines += [
                f"  // Motor PAP (Stepper) - NO BLOQUEANTE",
                f"  // ENA={cfg['ena']} DIR={cfg['dir']}->{cfg['dir_out']} STEP={cfg['step_out']}",
                f"  static bool {pfx}_ena_prev = false;",
                f"  static bool {pfx}_done = false;",
                f"  static uint16_t {pfx}_steps_sent = 0;",
                f"  static unsigned long {pfx}_last_pulse = 0;",
                f"  static bool {pfx}_step_state = false;",
                f"  static uint16_t {pfx}_target = 0;",
                f"",
                f"  bool _pap_ena = {cfg['ena']};",
                f"  bool _pap_start = _pap_ena && !{pfx}_ena_prev;",
                f"  bool _pap_stop = !_pap_ena && {pfx}_ena_prev;",
                f"  {pfx}_ena_prev = _pap_ena;",
                f"",
                f"  if (_pap_stop) {{",
                f"    {pfx}_done = false;",
                f"    {pfx}_steps_sent = 0;",
                f"    {pfx}_step_state = false;",
                f"    digitalWrite({DIGITAL_OUTPUTS[cfg['step_out']]}, LOW);",
                f"  }}",
                f"",
                f"  if ({rv} && _pap_ena && !{pfx}_done) {{",
                f"    digitalWrite({DIGITAL_OUTPUTS[cfg['dir_out']]}, {cfg['dir']});  // DIR",
            ]

            if cfg['steps_type'] == "0":
                lines.append(f"    {pfx}_target = {cfg['steps_val']};  // Constante")
            elif cfg['steps_type'] == "1":
                lines.append(f"    {pfx}_target = {cfg['steps_val']};  // Variable Vx")
            else:
                lines.append(f"    {pfx}_target = _C{cfg['steps_val'][1:]}_count;  // Contador Cx")

            lines += [
                f"    unsigned long _now = millis();",
                f"    if ({pfx}_steps_sent < {pfx}_target) {{",
                f"      if (_now - {pfx}_last_pulse >= {cfg['speed']}UL) {{",
                f"        {pfx}_step_state = !{pfx}_step_state;",
                f"        digitalWrite({DIGITAL_OUTPUTS[cfg['step_out']]}, {pfx}_step_state ? HIGH : LOW);",
                f"        {pfx}_last_pulse = _now;",
                f"        if ({pfx}_step_state == false) {pfx}_steps_sent++;",
                f"      }}",
                f"    }} else {{",
                f"      {pfx}_done = true;",
                f"    }}",
                f"  }}",
            ]
        if needs_guard:
            lines.append("  }")

    lines.append("")
    
    lines.append("  // === Escribir Salidas ===")
    for name in output_names:
        if name in pap_used_outputs:
            lines.append(f"  // {name} controlado por PAP (no sobreescribir)")
            continue
        if name in uses_pwm_outputs and name in PWM_OUTPUTS:
            pwm_define = f"USE_PWM_{name}"
            override_map = {"Q1": "O1", "Q3": "O3", "Q4": "O4", "Q7": "O7"}
            override = override_map.get(name, "0")
            out_var = f"_out_{name}"
            lines.append(f"  #ifdef {pwm_define}")
            lines.append(f"    uint8_t {out_var} = {name} | {override};")
            lines.append(f"    analogWrite({DIGITAL_OUTPUTS[name]}, {out_var}); // {name} PWM + override")
            lines.append(f"  #else")
            lines.append(f"    digitalWrite({DIGITAL_OUTPUTS[name]}, ({name} > 0 || {override})); // {name}")
            lines.append(f"  #endif")
        else:
            override_map = {"Q1": "O1", "Q2": "O2", "Q3": "O3", "Q4": "O4", "Q5": "O5", "Q6": "O6", "Q7": "O7"}
            override = override_map.get(name, "0")
            lines.append(f"  digitalWrite({DIGITAL_OUTPUTS[name]}, ({name} > 0 || {override})); // {name} OR override")
    lines.append("")

    if uses_lcd_std:
        std_refresh = "250"
        for rung in model.rungs:
            if rung.output.tool == DISPLAY_LCD_STD:
                std_refresh = _parse_lcd_refresh(rung.output.value)
                break
        pwm_ref = "Q1" if "Q1" in output_names else output_names[0]
        input_expr = ' + " " + '.join([f"String({name})" for name in input_names]) if input_names else '""'
        output_expr = ' + " " + '.join([f"String(({name}>0)?1:0)" for name in output_names]) if output_names else '""'
        lines += [
            "  // === Actualizar Display LCD (Estandar) ===",
            f"  if (millis() - _lcd_last_update >= (unsigned long)({std_refresh})) {{",
            "    _lcd_last_update = millis();",
            "    lcd.clear();",
            f"    lcd.setCursor(0, 0); lcd.print(\"{hw_profile[:8]} A0:\"); lcd.print(A0, DEC);",
            "    lcd.setCursor(0, 1); lcd.print(\"I: \" + String(" + input_expr + "));",
            "    lcd.setCursor(0, 2); lcd.print(\"Q: \" + String(" + output_expr + "));",
            f"    lcd.setCursor(0, 3); lcd.print(\"A1:\"); lcd.print(A1, DEC); lcd.print(\" PWM:{pwm_ref} \");",
            f"    uint8_t duty = map({pwm_ref}, 0, 255, 0, 99);",
            "    if (duty < 10) lcd.print(\"0\");",
            "    lcd.print(duty, DEC);",
            "  }",
            "",
        ]
    elif uses_lcd_custom:
        lines.append("  // Display LCD Custom activo")

    if uses_rs485:
        lines += [
            "",
            "  // === RS485 Background: Recibir respuesta de esclavo ===",
            "  if (RS485_MY_ADDR == 0 && _rs485_reply_pending) {",
            "    if (millis() - _rs485_pending_start > 500) {",
            "      _rs485_reply_pending = false;",
            "      _rs485_is_processing = false;",
            "    }",
            "    _rs485_check = millis();",
            "    while (rs485Serial.available()) {",
            "      char c = rs485Serial.read();",
            "      if (c == '\\n') {",
            "        _rs485_buf[_rs485_buf_pos] = '\\0';",
            "        char* colon = strchr(_rs485_buf, ':');",
            "        if (colon) {",
            "          *colon = '\\0';",
            "          _rs485_rx_val = (uint16_t)atoi(colon + 1);",
            "          _rs485_is_processing = true;",
            "        }",
            "        _rs485_buf_pos = 0;",
            "        break;",
            "      } else if (_rs485_buf_pos < 63) {",
            "        _rs485_buf[_rs485_buf_pos++] = c;",
            "      }",
            "    }",
            "  }",
        ]
        if rs485_my_addr != 0:
            lines += [
                "",
                "  // === RS485 Background: Atender solicitud de maestro ===",
                "  if (millis() - _rs485_check >= 10) {",
                "    _rs485_check = millis();",
                "    while (rs485Serial.available()) {",
                "      char c = rs485Serial.read();",
                "      if (c == '\\n') {",
                "        _rs485_buf[_rs485_buf_pos] = '\\0';",
                "        if (_rs485_buf[0] == '@' && _rs485_buf_pos >= 3) {",
                "          char buf[4]; buf[0] = _rs485_buf[1]; buf[1] = _rs485_buf[2]; buf[2] = '\\0';",
                "          uint8_t req_addr = (uint8_t)atoi(buf);",
                f"          if (req_addr == {rs485_my_addr}) {{",
                "            char req_tag = _rs485_buf[3];",
            ]
            for tag, var in rs485_rx_mapping.items():
                lines.append(f"            if (req_tag == '{tag}') {{ rs485Serial.print(\"{tag}:\"); rs485Serial.println({var}); }}")
            lines += [
                "          }",
                "        }",
                "        _rs485_buf_pos = 0;",
                "      } else if (_rs485_buf_pos < 63) {",
                "        _rs485_buf[_rs485_buf_pos++] = c;",
                "      }",
                "    }",
                "  }",
            ]

    # Apply SIGNAL_LAMP blinking to outputs
    if uses_signal_lamp:
        lines.append("")
        lines.append("  // === Señalización: Parpadeo de salidas ===")
        for ref in sorted(signal_lamp_configs):
            lines += [
                f"  if (_sig_{ref}_active) {{",
                f"    unsigned long _sig_{ref}_now = millis();",
                f"    unsigned long _sig_{ref}_elapsed = _sig_{ref}_now - _sig_{ref}_last_toggle;",
                f"    unsigned long _sig_{ref}_period = _sig_{ref}_state ? _sig_{ref}_on_ms : _sig_{ref}_off_ms;",
                f"    if (_sig_{ref}_elapsed >= _sig_{ref}_period) {{",
                f"      _sig_{ref}_state = !_sig_{ref}_state;",
                f"      _sig_{ref}_last_toggle = _sig_{ref}_now;",
                f"    }}",
                f"    {ref} = _sig_{ref}_state ? 1 : 0;",
                f"  }}",
            ]

    lines += ["}", ""]

    return "\n".join(lines)
