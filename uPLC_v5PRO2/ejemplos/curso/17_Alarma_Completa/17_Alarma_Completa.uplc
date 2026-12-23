{
  "project_name": "Sistema de Alarma Completo con Reporte Serial",
  "hardware_profile": "NANO_PRO",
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
              "tool": "OR_A",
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
        },
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "I2",
              "value": ""
            },
            {
              "tool": "OR_B",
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
        "ref": "M0",
        "value": ""
      },
      "comment": "OR: zona 1 (I1 puerta OR I2 ventana) -> M0"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "I3",
              "value": ""
            },
            {
              "tool": "OR_A",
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
        },
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "I4",
              "value": ""
            },
            {
              "tool": "OR_B",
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
        "ref": "M1",
        "value": ""
      },
      "comment": "OR: zona 2 (I3 movimiento OR I4 humo) -> M1"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "M0",
              "value": ""
            },
            {
              "tool": "NO",
              "ref": "I5",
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
        },
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "M1",
              "value": ""
            },
            {
              "tool": "NO",
              "ref": "I5",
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
        "ref": "M2",
        "value": ""
      },
      "comment": "(M0 OR M1) AND I5 armado -> M2 alarma"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "M2",
              "value": ""
            },
            {
              "tool": "CTU",
              "ref": "C0",
              "value": "99,TRUE"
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
        "ref": "",
        "value": ""
      },
      "comment": "CTU: cuenta eventos de alarma en C0"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "M2",
              "value": ""
            },
            {
              "tool": "TON",
              "ref": "T0",
              "value": "5000"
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
        "ref": "M3",
        "value": ""
      },
      "comment": "TON 5s retardo sirena (confirmacion antes de alarma total)"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "T0",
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
        "ref": "Q1",
        "value": ""
      },
      "comment": "Sirena + baliza: Q1 + SIGNAL_LAMP Q3"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "M2",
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
        "tool": "SERIAL_TX",
        "ref": "",
        "value": "9600|const|10000|M2|I1,I2,I3,I4,I5,M2,C0,Q1"
      },
      "comment": "Serial TX: reportar evento alarma a consola PC"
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
        "tool": "DISPLAY_LCD_CUSTOM",
        "ref": "",
        "value": "Z1:{I1}{I2}|Z2:{I3}{I4}|Arm:{I5}|Eventos:{C0}|@REF=500"
      },
      "comment": "LCD: estado del sistema"
    }
  ],
  "dashboard_config": {}
}