{
  "project_name": "Cinta Transportadora Clasificadora",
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
        "ref": "M0",
        "value": ""
      },
      "comment": "Enable: I1 -> M0"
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
              "tool": "CTU",
              "ref": "C0",
              "value": "12,TRUE"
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
      "comment": "CTU: sensor I2 cuenta piezas buenas en C0 (lote 12)"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "CMP_GT",
              "ref": "A0",
              "value": "200"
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
      "comment": "CMP_GT: if A0 > 200 (pieza pesada/diferente) -> Q2 rechazo"
    },
    {
      "branches": [
        {
          "cells": [
            {
              "tool": "NO",
              "ref": "C0",
              "value": ""
            },
            {
              "tool": "AND_A",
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
              "tool": "NC",
              "ref": "Q2",
              "value": ""
            },
            {
              "tool": "AND_B",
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
      "comment": "AND: lote completo (C0) AND calidad OK (NC Q2) -> M1 lote bueno"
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
        "value": "500,500"
      },
      "comment": "SIGNAL_LAMP: baliza intermitente cuando lote completado"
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
        "tool": "CTR",
        "ref": "C0",
        "value": ""
      },
      "comment": "CTR: I3 reset manual de contador C0"
    }
  ],
  "dashboard_config": {}
}