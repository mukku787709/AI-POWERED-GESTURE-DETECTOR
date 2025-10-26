import cv2

print('Available cameras:')
for i in range(10):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        print(f'Camera {i}: Open')
        cap.release()
    else:
        print(f'Camera {i}: Closed')
