import argparse
import yaml
import cv2
import torch
import os

from src.logger import setup_logger, log_event
from src.alerts import AlertManager
from src.tracker import PersonTracker
from src.inference import ViolenceDetectorPipeline
from models.architecture import CNNLSTM

def load_system(config_path):
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)
        
    logger = setup_logger(config)
    logger.info("Initializing AI CCTV Violence Detection System")

    tracker = PersonTracker(config, logger)
    alert_manager = AlertManager(config, logger)
    
    model = CNNLSTM()
    model_path = config['classifier'].get('model_path', '')
    
    if os.path.exists(model_path):
        logger.info(f"Loading trained weights from: {model_path}")
        model.load_state_dict(torch.load(model_path, map_location='cpu'))
    else:
        logger.warning(f"No trained weights found at {model_path}. Proceeding with untrained model for demo purposes.")

    detector_pipeline = ViolenceDetectorPipeline(config, logger, model)
    
    return config, logger, tracker, detector_pipeline, alert_manager

def main(config_path):
    config, logger, tracker, detector, alert_manager = load_system(config_path)

    camera_source = config['camera'].get('source', 0)
    cap = cv2.VideoCapture(camera_source)

    if not cap.isOpened():
        logger.critical(f"Failed to open camera source: {camera_source}")
        return

    logger.info("Starting monitoring loop. Press 'q' to exit.")

    violence_prob = 0.0
    risk_score = 0.0
    violence_thresh = config['classifier'].get('violence_threshold', 0.7)
    alert_thresh = config['risk_assessment'].get('alert_threshold', 0.85)

    overlay_text = "Status: SAFE"
    overlay_color = (0, 255, 0) 

    while True:
        ret, frame = cap.read()
        if not ret:
            logger.warning("End of video stream or failed frame grab.")
            break

        detections = tracker.detect(frame)
        
        v_prob, r_score = detector.step(frame, detections)
        
        if v_prob is not None:
            violence_prob = v_prob
            risk_score = r_score

        if risk_score > alert_thresh:
            overlay_text = "Status: CRITICAL ALERT"
            overlay_color = (0, 0, 255) 
            log_event(logger, "ALERT_TRIGGERED", f"{len(detections)} people detected displaying fight behaviors.", risk_score)
            alert_manager.trigger_alert(risk_score, "Violent altercation captured on camera.")
        elif risk_score > violence_thresh:
            overlay_text = "Status: SUSPICIOUS"
            overlay_color = (0, 165, 255) 
            log_event(logger, "HIGH_RISK", f"Suspicious behavior tracked.", risk_score)
        else:
            overlay_text = "Status: SAFE"
            overlay_color = (0, 255, 0) 

        vis_frame = tracker.draw_detections(frame, detections, color=(255, 0, 0)) 
        
        cv2.putText(vis_frame, overlay_text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, overlay_color, 3)
        cv2.putText(vis_frame, f"Violence Prob: {violence_prob:.2f}", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(vis_frame, f"Risk Score: {risk_score:.2f}", (20, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        cv2.imshow("CCTV Feed", vis_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()
    logger.info("System Shut Down.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser("CCTV Violence Detection")
    parser.add_argument("--config", type=str, default="configs/config.yaml", help="Path to YAML configuration")
    args = parser.parse_args()
    
    main(args.config)
