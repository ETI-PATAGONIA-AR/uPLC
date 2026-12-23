{
  "project_name": "Control de Aforo con Contador Personas",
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
              "tool": "CTU",
              "ref": "C0",
              "value": "50,TRUE"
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
      "comment": "CTU: sensor entrada I1 cuenta personas dentro C0"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "I2",
              "value": ""
            },
            {
              "tool": "CTD",
              "ref": "C0",
              "value": "50,TRUE"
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
      "comment": "CTD: sensor salida I2 descuenta personas C0"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "CMP_GT",
              "ref": "C0",
              "value": "45"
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
      "comment": "CMP_GT: si personas > 45 -> pre-alarma Q1 (aforo casi lleno)"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "CMP_GT",
              "ref": "C0",
              "value": "49"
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
      "comment": "CMP_GT: si personas >= 50 -> alarma maxima capacidad Q2 + cierre"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "Q2",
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
        "tool": "SIGNAL_LAMP",
        "ref": "Q3",
        "value": "300,300"
      },
      "comment": "SIGNAL_LAMP: baliza roja cuando alarma de aforo"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "CMP_EQ",
              "ref": "C0",
              "value": "0"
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
        "ref": "Q4",
        "value": ""
      },
      "comment": "CMP_EQ: C0 = 0 -> local vacio Q4"
    }
  ],
  "dashboard_config": {}
}