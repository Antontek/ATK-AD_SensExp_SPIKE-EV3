# Python Example for ATK AD Sensor Expander (Regular)
# Author : Anthony Hsu
# Date   : 2026.11.24
from ATK_ADExp_Lib import *
from pybricks.tools import wait

board = AtkADExp()   # auto search, or AtkADExp(Port.A)

while True:
    io1, io2, io3, io4 = board.read()          # 0..255
    d1 = board.digital(1)                      # 0 / 1, threshold 128
    print(io1, io2, io3, io4, "D1:", d1)
    wait(100)
