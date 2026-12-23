{
  "project_name": "18_PRO_Servo_PWM_MultiPin",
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
        "tool": "MAP",
        "ref": "V0",
        "value": "src=A0,in_min=0,in_max=255,out_min=0,out_max=180"
      },
      "comment": "Map A0 a 0-180"
    },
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
        "tool": "SERVO_PWM",
        "ref": "Q3",
        "value": "0,180,V0,raw"
      },
      "comment": "Servo en Q3 (PWM PRO)"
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
        "tool": "PWM",
        "ref": "Q7",
        "value": "A1"
      },
      "comment": "PWM libre en Q7"
    },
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
        "tool": "DISPLAY_LCD_CUSTOM",
        "ref": "LCD",
        "value": "PRO SERVO/PWM|A0={A0} A1={A1}|V0 ang={V0}|Q3 SERVO Q7 PWM|@REF=300"
      },
      "comment": "Monitoreo"
    }
  ]
}
