#==================================================================
# uPLC_v5PRO2/core/serial_comm.py - ETI Patagonia - prof.martintorres@educ.ar
#==================================================================

import threading
import time
from typing import Optional, Dict, Any, Callable

try:
    import serial
except ImportError:
    serial = None


class SerialComm:
    PROTOCOL_FORMAT = "IN:D0={D0},D1={D1},D2={D2},D3={D3},D4={D4},D5={D5}|OUT:Q1={Q1},Q2={Q2},Q3={Q3},Q4={Q4},Q5={Q5},Q6={Q6},Q7={Q7}|ANA:A0={A0},A1={A1}|PWM:P0={P0},P1={P1},P2={P2},P3={P3}"

    def __init__(self, port: str = "COM3", baudrate: int = 115200):
        self.port = port
        self.baudrate = baudrate
        self._ser: Optional[Any] = None
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._on_data_callback: Optional[Callable[[Dict[str, int]], None]] = None

        self._digital_inputs = {f"D{i}": 0 for i in range(6)}
        self._digital_outputs = {f"Q{i+1}": 0 for i in range(7)}
        self._analog_inputs = {"A0": 0, "A1": 0}
        self._pwm_outputs = {"P0": 0, "P1": 0, "P2": 0, "P3": 0}

    def connect(self) -> bool:
        if serial is None:
            return False
        try:
            self._ser = serial.Serial(self.port, self.baudrate, timeout=0.1)
            self._running = True
            self._thread = threading.Thread(target=self._read_loop, daemon=True)
            self._thread.start()
            return True
        except Exception:
            return False

    def disconnect(self):
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1)
        if self._ser and self._ser.is_open:
            self._ser.close()
        self._ser = None

    def is_connected(self) -> bool:
        return self._ser is not None and self._ser.is_open

    def set_on_data(self, callback: Callable[[Dict[str, int]], None]):
        self._on_data_callback = callback

    def send_command(self, cmd: str):
        if self._ser and self._ser.is_open:
            try:
                self._ser.write((cmd + "\n").encode("utf-8"))
            except Exception:
                pass

    def force_input(self, port: str, value: int):
        cmd = f"SET:{port}={value}"
        self.send_command(cmd)

    def force_output(self, port: str, value: int):
        cmd = f"SET:{port}={value}"
        self.send_command(cmd)

    def set_pwm(self, channel: int, value: int):
        if 0 <= channel <= 3:
            cmd = f"PWM:{channel}={value}"
            self.send_command(cmd)

    def query_status(self):
        self.send_command("STATUS?")

    def get_last_values(self) -> Dict[str, Dict[str, int]]:
        return {
            "IN": self._digital_inputs.copy(),
            "OUT": self._digital_outputs.copy(),
            "ANA": self._analog_inputs.copy(),
            "PWM": self._pwm_outputs.copy(),
        }

    def _read_loop(self):
        buffer = ""
        while self._running:
            try:
                if self._ser and self._ser.in_waiting > 0:
                    data = self._ser.read(self._ser.in_waiting).decode("utf-8", errors="ignore")
                    buffer += data
                    while "\n" in buffer:
                        line, buffer = buffer.split("\n", 1)
                        if line.strip():
                            self._parse_line(line.strip())
                else:
                    time.sleep(0.01)
            except Exception:
                time.sleep(0.1)

    def _parse_line(self, line: str):
        try:
            if line.startswith("IN:"):
                self._parse_section(line[3:], self._digital_inputs)
            elif line.startswith("OUT:"):
                self._parse_section(line[4:], self._digital_outputs)
            elif line.startswith("ANA:"):
                self._parse_section(line[4:], self._analog_inputs)
            elif line.startswith("PWM:"):
                self._parse_section(line[4:], self._pwm_outputs)
            elif "|" in line:
                for part in line.split("|"):
                    if part.startswith("IN:"):
                        self._parse_section(part[3:], self._digital_inputs)
                    elif part.startswith("OUT:"):
                        self._parse_section(part[4:], self._digital_outputs)
                    elif part.startswith("ANA:"):
                        self._parse_section(part[4:], self._analog_inputs)
                    elif part.startswith("PWM:"):
                        self._parse_section(part[4:], self._pwm_outputs)
            if self._on_data_callback:
                self._on_data_callback(self.get_last_values())
        except Exception:
            pass

    def _parse_section(self, data: str, target: Dict[str, int]):
        for pair in data.split(","):
            if "=" in pair:
                k, v = pair.split("=", 1)
                try:
                    target[k.strip()] = int(v.strip())
                except ValueError:
                    pass