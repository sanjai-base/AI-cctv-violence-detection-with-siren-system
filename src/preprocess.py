import os
import yaml
from data_prep import extract_frames
from tqdm import tqdm

def main():
    config_path = os.path.join(os.path.dirname(__file__), "..", "configs", "config.yaml")
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    raw_dir = config['dataset']['raw_video_dir']
    processed_dir = config['dataset']['processed_frames_dir']
    seq_length = config['classifier'].get('sequence_length', 16)
    img_size = tuple(config['classifier'].get('image_size', [224, 224]))

    print(f"Starting preprocessing from {raw_dir} to {processed_dir}")
    
    for class_name in ['Fight', 'NonFight']:
        class_raw_dir = os.path.join(raw_dir, class_name)
        class_processed_dir = os.path.join(processed_dir, class_name)
        
        if not os.path.exists(class_raw_dir):
            print(f"Directory {class_raw_dir} not found. Skipping.")
            continue
            
        os.makedirs(class_processed_dir, exist_ok=True)
        
        videos = [v for v in os.listdir(class_raw_dir) if v.endswith(('.mp4', '.avi', '.mov', '.mkv'))]
        print(f"Processing {len(videos)} videos for class: {class_name}")
        
        for video in tqdm(videos):
            video_path = os.path.join(class_raw_dir, video)
            extract_frames(video_path, class_processed_dir, sequence_length=seq_length, img_size=img_size)

    print("Preprocessing complete.")

if __name__ == "__main__":
    main()
