{
  "project_name": "19_PRO_PAP_Configurable",
  "hardware_profile": "NANO_PRO",
  "rungs": [
    {
      "branches": [
        {
          "cells": [
            { "tool": "NO", "ref": "I1", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" }
          ]
        }
      ],
      "output": {
        "tool": "COIL",
        "ref": "M0",
        "value": ""
      },
      "comment": "ENA PAP"
    },
    {
      "branches": [
        {
          "cells": [
            { "tool": "NO", "ref": "I2", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" }
          ]
        }
      ],
      "output": {
        "tool": "COIL",
        "ref": "M1",
        "value": ""
      },
      "comment": "DIR lógico"
    },
    {
      "branches": [
        {
          "cells": [
            { "tool": "ADC", "ref": "A0", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" }
          ]
        }
      ],
      "output": {
        "tool": "MAP",
        "ref": "V0",
        "value": "src=A0,in_min=0,in_max=255,out_min=100,out_max=2000"
      },
      "comment": "Pasos objetivo"
    },
    {
      "branches": [
        {
          "cells": [
            { "tool": "NO", "ref": "M0", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" }
          ]
        }
      ],
      "output": {
        "tool": "PAP",
        "ref": "PAP",
        "value": "M0,M1,1,V0,500,Q2,Q7"
      },
      "comment": "PAP DIR=Q2 STEP=Q7"
    },
    {
      "branches": [
        {
          "cells": [
            { "tool": "NO", "ref": "M0", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" },
            { "tool": "", "ref": "", "value": "" }
          ]
        }
      ],
      "output": {
        "tool": "DISPLAY_LCD_CUSTOM",
        "ref": "LCD",
        "value": "PRO PAP CONFIG|ENA={M0} DIR={M1}|A0={A0} V0={V0}|DIR=Q2 STEP=Q7|@REF=300"
      },
      "comment": "Monitoreo"
    }
  ]
}
