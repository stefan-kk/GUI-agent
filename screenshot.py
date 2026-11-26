import mss

with mss.MSS() as sct:
    sct.shot(output="my_screen.png")

print("截图完成，已保存为 my_screen.png")

