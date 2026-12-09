import cv2
from ultralytics import YOLO

def main():
    # Load custom fine-tuned Philippine vehicle model
    model = YOLO("models/vectra_ph_yolov8n.pt")
    cap = cv2.VideoCapture("traffic.mp4")

    # Virtual lane detection zone (x1, y1, x2, y2) on  640 x 480 frame
    ROI_BOX = (210, 230, 445, 465)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        frame = cv2.resize(frame, (640, 480))
        cv2.rectangle(frame, (ROI_BOX[0], ROI_BOX[1]), (ROI_BOX[2], ROI_BOX[3]), (255, 0, 0), 2)

        results = model(frame, conf=0.4, verbose=False)
        vehicle_count = 0

        for box in results[0].boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
            label = model.names[int(box.cls[0])]

            # Check if vehicle center is inside the blue ROI lane box
            if ROI_BOX[0] < cx < ROI_BOX[2] and ROI_BOX[1] < cy < ROI_BOX[3]:
                vehicle_count += 1
                color = (0, 255, 0) # Green = inside lane

            else: 
                color = (0, 165, 255) # Orange = outside lane

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, label, (x1, y1 - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            cv2.circle(frame, (cx, cy), 4, color, -1)

        # Congestion threshold logic
        state= "HEAVY" if vehicle_count >= 4 else "NORMAL"
        state_color = (0, 0, 255) if state == "HEAVY" else (0, 255, 0)

        cv2.putText(frame, f"PH Queue: {vehicle_count} | State: {state}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, state_color, 2)

        cv2.imshow("VECTRA-PH: Edge Vision Node", frame)

        # Press "q" on the video window to quit
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()