{
  "project_name": "Ejemplo_CONTADOR_UpDown_RESET",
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
              "value": "3,TRUE"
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
              "ref": "I2",
              "value": ""
            },
            {
              "tool": "CTD",
              "ref": "C1",
              "value": "4,TRUE"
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
              "tool": "NO",
              "ref": "C1",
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
        "tool": "CTR",
        "ref": "C0",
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
        "tool": "CTR",
        "ref": "C1",
        "value": ""
      },
      "comment": ""
    }
  ],
  "hardware_profile": "NANO_PRO"
}