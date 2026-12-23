{
  "project_name": "Arranque Estrella-Delta con Protecciones",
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
        "ref": "M0",
        "value": ""
      },
      "comment": "Marcha/Paro con auto-retencion: I1 SET M0, I2 RESET M0"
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
              "tool": "TON",
              "ref": "T0",
              "value": "3000"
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
      "comment": "TON 3s: estrella Q1 activa por 3 segundos desde M0"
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
        "tool": "TOFF",
        "ref": "T1",
        "value": "500"
      },
      "comment": "TOFF 500ms: pausa antes de pasar a delta (evita corto)"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "M1",
              "value": ""
            },
            {
              "tool": "NC",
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
            }
          ]
        }
      ],
      "output": {
        "tool": "COIL",
        "ref": "Q1",
        "value": ""
      },
      "comment": "Salida estrella: M1 AND NC(Q2) enclavamiento con delta"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "T1",
              "value": ""
            },
            {
              "tool": "NC",
              "ref": "Q1",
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
      "comment": "Salida delta: T1_done AND NC(Q1) enclavamiento con estrella"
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
              "ref": "Q2",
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
            }
          ]
        },
        {
          "cells": [
            {
              "tool": "NC",
              "ref": "M0",
              "value": ""
            },
            {
              "tool": "NC",
              "ref": "Q2",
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
            }
          ]
        }
      ],
      "output": {
        "tool": "COIL",
        "ref": "Q3",
        "value": ""
      },
      "comment": "XNOR: M0 (comando) vs Q2 (feedback) = monitor sincronia"
    }
  ],
  "dashboard_config": {}
}