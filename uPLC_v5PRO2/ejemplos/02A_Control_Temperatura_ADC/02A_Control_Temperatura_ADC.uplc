{
  "project_name": "02_Control_Temperatura_ADC",
  "rungs": [
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "I1",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            }
          ]
        }
      ],
      "output": {
        "tool": "DISPLAY_LCD_CUSTOM",
        "ref": "LCD",
        "value": "-- Demo CtrlTEMP --|T ALTA= {Q1}  T BAJA= {Q2}|PWM= {V1}|Q3= {Q3}"
      },
      "comment": "On-Off"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "ADC",
              "ref": "A0",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            }
          ]
        }
      ],
      "output": {
        "tool": "SET_VAR",
        "ref": "V0",
        "value": "A0"
      },
      "comment": "Leer sensor temperatura A0 y guardar en V0"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "ADC",
              "ref": "A1",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            }
          ]
        }
      ],
      "output": {
        "tool": "SET_VAR",
        "ref": "V1",
        "value": ""
      },
      "comment": "Leer potenciometro A1 (setpoint) y guardar en V1"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "CMP_GT",
              "ref": "V0",
              "value": "20"
            },
            {
              "tool": "CMP_LT",
              "ref": "V0",
              "value": "180"
            },
            {
              "tool": "NO",
              "ref": "I1",
              "value": ""
            },
            {
              "tool": "NO",
              "ref": "M0",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            }
          ]
        }
      ],
      "output": {
        "tool": "PWM",
        "ref": "Q6",
        "value": "V1"
      },
      "comment": "Si temperatura en rango valido (8-200), PWM con duty de V1"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "CMP_GT",
              "ref": "V0",
              "value": "180"
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "NO",
              "ref": "I1",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            }
          ]
        }
      ],
      "output": {
        "tool": "COIL",
        "ref": "Q1",
        "value": ""
      },
      "comment": "Alarma temperatura alta (>180)"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "CMP_LT",
              "ref": "V0",
              "value": "40"
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "NO",
              "ref": "I1",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            }
          ]
        }
      ],
      "output": {
        "tool": "COIL",
        "ref": "Q2",
        "value": ""
      },
      "comment": "Alarma temperatura baja (<20)"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "I1",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            }
          ]
        }
      ],
      "output": {
        "tool": "COIL",
        "ref": "Q3",
        "value": ""
      },
      "comment": "Control manual: boton I1 activa salida Q3"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "I1",
              "value": ""
            },
            {
              "tool": "CMP_LT",
              "ref": "V0",
              "value": "A1-10"
            },
            {
              "tool": "NC",
              "ref": "M1",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            }
          ]
        }
      ],
      "output": {
        "tool": "COIL",
        "ref": "M0",
        "value": ""
      },
      "comment": "Histeresis"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "I1",
              "value": ""
            },
            {
              "tool": "CMP_GT",
              "ref": "V0",
              "value": "A1+5"
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            }
          ]
        }
      ],
      "output": {
        "tool": "COIL",
        "ref": "M1",
        "value": ""
      },
      "comment": "Histeresis"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "I1",
              "value": ""
            },
            {
              "tool": "NO",
              "ref": "M0",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            },
            {
              "tool": "",
              "ref": "",
              "value": ""
            }
          ]
        }
      ],
      "output": {
        "tool": "COIL",
        "ref": "Q4",
        "value": ""
      },
      "comment": "Llamado encendido CALDERA"
    }
  ],
  "hardware_profile": "NANO_PRO"
}