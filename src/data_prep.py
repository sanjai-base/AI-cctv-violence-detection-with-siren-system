import os
import cv2
import glob
import torch
import numpy as np
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from PIL import Image

def extract_frames(video_path, output_dir, sequence_length=16, img_size=(224, 224)):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return []

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames < sequence_length:
        return []

    indices = np.linspace(0, total_frames - 1, sequence_length, dtype=int)
    
    extracted = []
    video_name = os.path.basename(video_path).split('.')[0]
    vid_output_dir = os.path.join(output_dir, video_name)
    os.makedirs(vid_output_dir, exist_ok=True)

    for i, frame_idx in enumerate(indices):
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if ret:
            frame = cv2.resize(frame, img_size)
            out_path = os.path.join(vid_output_dir, f"frame_{i:03d}.jpg")
            cv2.imwrite(out_path, frame)
            extracted.append(out_path)
            
    cap.release()
    return extracted

class VideoSequenceDataset(Dataset):
    def __init__(self, root_dir, transform=None, sequence_length=16):
        self.root_dir = root_dir
        self.transform = transform
        self.sequence_length = sequence_length
        self.classes = ['NonFight', 'Fight']
        self.data_paths = []
        self.labels = []

        for class_idx, class_name in enumerate(self.classes):
            class_dir = os.path.join(root_dir, class_name)
            if not os.path.exists(class_dir):
                continue
                
            for vid_folder in os.listdir(class_dir):
                vid_path = os.path.join(class_dir, vid_folder)
                if os.path.isdir(vid_path):
                    frames = sorted(glob.glob(os.path.join(vid_path, "*.jpg")))
                    if len(frames) == sequence_length:
                        self.data_paths.append(frames)
                        self.labels.append(class_idx)

    def __len__(self):
        return len(self.data_paths)

    def __getitem__(self, idx):
        frames_paths = self.data_paths[idx]
        label = self.labels[idx]

        sequence = []
        for path in frames_paths:
            img = Image.open(path).convert('RGB')
            if self.transform:
                img = self.transform(img)
            sequence.append(img)
            
        sequence = torch.stack(sequence, dim=1)
        return sequence, label
        
def get_dataloaders(frames_dir, batch_size=4, seq_length=16, split_ratio=0.8):
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    dataset = VideoSequenceDataset(root_dir=frames_dir, transform=transform, sequence_length=seq_length)
    if len(dataset) == 0:
        return None, None
        
    train_size = int(split_ratio * len(dataset))
    val_size = len(dataset) - train_size
    train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size])

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=2)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=2)

    return train_loader, val_loader
