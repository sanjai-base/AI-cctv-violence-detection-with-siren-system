import torch
import cv2
from torchvision import transforms
from PIL import Image
import numpy as np

class ViolenceDetectorPipeline:
    def __init__(self, config, logger, model):
        self.config = config
        self.logger = logger
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        self.model = model.to(self.device)
        self.model.eval()

        self.sequence_length = self.config['classifier'].get('sequence_length', 16)
        image_size = self.config['classifier'].get('image_size', [224, 224])
        
        self.transform = transforms.Compose([
            transforms.Resize(tuple(image_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

        self.frame_buffer = []

    def preprocess_sequence(self):
        tensor_sequence = []
        for frame in self.frame_buffer:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            tensor_img = self.transform(img)
            tensor_sequence.append(tensor_img)
            
        seq_tensor = torch.stack(tensor_sequence, dim=1)
        seq_tensor = seq_tensor.unsqueeze(0)
        
        return seq_tensor.to(self.device)

    def assess_risk(self, num_people, base_violence_prob):
        risk_score = base_violence_prob
        
        if num_people >= 2 and base_violence_prob > 0.4:
            risk_score += 0.15 

        risk_score = min(risk_score, 1.0)
        return risk_score

    def step(self, frame, detections):
        self.frame_buffer.append(frame)
        
        if len(self.frame_buffer) < self.sequence_length:
            return None, None
            
        if len(self.frame_buffer) > self.sequence_length:
            self.frame_buffer.pop(0) 

        input_tensor = self.preprocess_sequence()
        with torch.no_grad():
            outputs = self.model(input_tensor)
            probs = torch.nn.functional.softmax(outputs, dim=1)
            violence_prob = probs[0][1].item() 

        num_people = len(detections)
        risk_score = self.assess_risk(num_people, violence_prob)
        
        return violence_prob, risk_score
