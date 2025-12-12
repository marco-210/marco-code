import serial
import pyvjoy  # vJoy 的 Python 库

# 初始化串口
ser = serial.Serial('com3', 9600)  # 替换为你的串口号

# 初始化 vJoy
j = pyvjoy.VJoyDevice(1)  # 使用 vJoy 设备 1

while True:
    # 读取串口数据
    data = ser.readline().decode().strip()
    if data:
        # 解析数据（格式：X,Y,Button）
        x, y, button = map(int, data.split(','))
        
        # 映射到 vJoy
        j.data.wAxisX = int(x * 32767 / 1023)  # X 轴（0-1023 映射到 0-32767）
        j.data.wAxisY = int(y * 32767 / 1023)  # Y 轴（0-1023 映射到 0-32767）
        j.data.lButtons = button  # 按钮
        j.update()  # 更新 vJoy 设备