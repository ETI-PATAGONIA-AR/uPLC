{
  "project_name": "20_DashBOARD",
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
              "ref": "VI1",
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
      "comment": ""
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
      "comment": ""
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
      "comment": ""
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
        "tool": "PWM",
        "ref": "Q3",
        "value": "A0"
      },
      "comment": ""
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
        "tool": "DASHBOARD",
        "ref": "",
        "value": ""
      },
      "comment": ""
    }
  ],
  "dashboard_config": {
    "widgets": [
      {
        "type": "INPUT",
        "port": "I1",
        "name": "ESTADO: On Off",
        "msg": "TEXTO",
        "size": 14,
        "color": "#3498db",
        "value": 0,
        "x": 45,
        "y": 202
      },
      {
        "type": "OUTPUT",
        "port": "Q1",
        "name": "Relay 1",
        "msg": "TEXTO",
        "size": 14,
        "color": "#3498db",
        "value": 0,
        "x": 452,
        "y": 200
      },
      {
        "type": "PWM",
        "port": "Q3",
        "name": "PWM",
        "msg": "TEXTO",
        "size": 14,
        "color": "#3498db",
        "value": 0,
        "x": 254,
        "y": 300
      },
      {
        "type": "ADC",
        "port": "A0",
        "name": "Potenciometro",
        "msg": "TEXTO",
        "size": 14,
        "color": "#3498db",
        "value": 47,
        "x": 251,
        "y": 199
      },
      {
        "type": "TEXT",
        "port": "",
        "name": "TEXTO",
        "msg": "Ejemplo DashBOARD",
        "size": 18,
        "color": "#3498db",
        "value": 0,
        "x": 174,
        "y": 82
      },
      {
        "type": "INPUT",
        "port": "VI1",
        "name": "ON-OFF",
        "msg": "TEXTO",
        "size": 14,
        "color": "#3498db",
        "value": 0,
        "x": 46,
        "y": 301
      },
      {
        "type": "TEXT",
        "port": "",
        "name": "TEXTO",
        "msg": "ENTRADAS",
        "size": 14,
        "color": "#27ae60",
        "value": 0,
        "x": -2,
        "y": 157
      },
      {
        "type": "TEXT",
        "port": "",
        "name": "TEXTO",
        "msg": "SALIDAS",
        "size": 14,
        "color": "#e74c3c",
        "value": 0,
        "x": 402,
        "y": 166
      },
      {
        "type": "TEXT",
        "port": "",
        "name": "TEXTO",
        "msg": "ENTRADA ANALOGICA",
        "size": 14,
        "color": "#f39c12",
        "value": 0,
        "x": 219,
        "y": 165
      },
      {
        "type": "TEXT",
        "port": "",
        "name": "TEXTO",
        "msg": "SALIDA ANALOGICA",
        "size": 14,
        "color": "#f39c12",
        "value": 0,
        "x": 207,
        "y": 263
      },
      {
        "type": "TEXT",
        "port": "",
        "name": "TEXTO",
        "msg": "ETI Patagonia",
        "size": 24,
        "color": "#3498db",
        "value": 0,
        "x": 174,
        "y": 59
      },
      {
        "type": "TEXT",
        "port": "",
        "name": "TEXTO",
        "msg": "prof.martintorres@educ.ar",
        "size": 14,
        "color": "#ffffff",
        "value": 0,
        "x": 173,
        "y": 101
      },
      {
        "type": "INPUT",
        "port": "I2",
        "name": "pulsador I2",
        "msg": "TEXTO",
        "size": 14,
        "color": "#3498db",
        "value": 1,
        "x": 45,
        "y": 393
      },
      {
        "type": "OUTPUT",
        "port": "Q2",
        "name": "Relay 2",
        "msg": "TEXTO",
        "size": 14,
        "color": "#3498db",
        "value": 1,
        "x": 446,
        "y": 280
      }
    ]
  }
}