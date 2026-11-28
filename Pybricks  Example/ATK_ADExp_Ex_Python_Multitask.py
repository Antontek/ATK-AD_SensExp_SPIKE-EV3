# Python Example for ATK AD Sensor Expander (Multitask)
# Author : Anthony Hsu
# Date   : 2026.11.24
from ATK_ADExp_Lib import *
from ATK_PS2_Lib import *
from pybricks.tools import wait, multitask, run_task

board = AtkADExp()   # inside run_task(), await every read
data = (0, 0, 0, 0)

async def read_task():
    global data
    while True:
        data = await board.read()
        await wait(10)

async def print_task():
    while True:
        io1, io2, io3, io4 = data
        print(io1, io2, io3, io4)
        await wait(100)

run_task(multitask(read_task(), print_task()))
