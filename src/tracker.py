from ultralytics import YOLO
import cv2
import numpy as np

class PersonTracker:
    def __init__(self, config, logger):
        self.logger = logger
        self.config = config['detection']
        
        yolo_model_path = self.config.get('yolo_model', 'yolov8n.pt')
        self.logger.info(f"Loading YOLO model from {yolo_model_path}...")
        
        try:
            self.model = YOLO(yolo_model_path)
        except Exception as e:
            self.logger.critical(f"Failed to load YOLO model: {e}")
            raise e

        self.target_classes = self.config.get('target_classes', [0])
        self.conf_threshold = self.config.get('confidence_threshold', 0.5)

    def detect(self, frame):
        results = self.model.predict(
            source=frame,
            conf=self.conf_threshold,
            classes=self.target_classes,
            verbose=False 
        )

        detections = []
        if len(results) > 0:
            boxes = results[0].boxes
            for box in boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                conf = float(box.conf[0])
                detections.append((x1, y1, x2, y2, conf))

        return detections

    def draw_detections(self, frame, detections, color=(0, 255, 0)):
        out_frame = frame.copy()
        for (x1, y1, x2, y2, conf) in detections:
            cv2.rectangle(out_frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(out_frame, f"Person: {conf:.2f}", (x1, y1 - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
        return out_frame
