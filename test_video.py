import cv2

# 打开摄像头，0表示默认摄像头
cap = cv2.VideoCapture(2)

# 检查摄像头是否成功打开
if not cap.isOpened():
    print("无法打开摄像头")
    exit()

print("按 'q' 键退出程序")

while True:
    # 读取一帧
    ret, frame = cap.read()
    
    # 如果读取失败
    if not ret:
        print("无法读取帧，退出...")
        break
    
    # 显示图像
    cv2.imshow('Camera', frame)
    
    # 按下'q'键退出
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# 释放摄像头并关闭所有窗口
cap.release()
cv2.destroyAllWindows()