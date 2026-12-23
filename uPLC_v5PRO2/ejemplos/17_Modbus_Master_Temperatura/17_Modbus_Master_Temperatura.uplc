{
  "project_name": "Modbus_Master_Temperatura",
  "rungs": [
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "TON",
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
        "tool": "TON",
        "ref": "T0",
        "value": "500"
      },
      "comment": "Timer cada 500ms para polling Modbus"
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
        "tool": "MB_READ",
        "ref": "MB0",
        "value": "2"
      },
      "comment": "Leer temperatura del esclavo ID=2, guardar en MB0"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "CMP_GT",
              "ref": "MB0",
              "value": "80"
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
      "comment": "Si temperatura > 80C, activar alarma Q1"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "CMP_GT",
              "ref": "MB0",
              "value": "30"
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
        "value": "1"
      },
      "comment": "Si temp > 30C, preparar comando V0=1"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "CMP_GT",
              "ref": "MB0",
              "value": "30"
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
        "tool": "MB_WRITE",
        "ref": "V0",
        "value": "3"
      },
      "comment": "Enviar comando V0 al esclavo ID=3 (ventilador)"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "CMP_LT",
              "ref": "MB0",
              "value": "28"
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
        "value": "0"
      },
      "comment": "Si temp < 28C (histeresis), preparar V0=0"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "CMP_LT",
              "ref": "MB0",
              "value": "28"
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
        "tool": "MB_WRITE",
        "ref": "V0",
        "value": "3"
      },
      "comment": "Enviar comando apagado al ventilador"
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
        "ref": "Q2",
        "value": ""
      },
      "comment": "Control manual: I1 activa salida local Q2"
    }
  ],
  "hardware_profile": "NANO_PRO"
}