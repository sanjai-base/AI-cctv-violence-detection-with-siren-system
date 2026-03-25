import os
import subprocess
import argparse
import glob
import shutil
import re

def download_specific_folder(dataset_name, target_folder, out_dir="data/raw/NonFight", limit=None):
    os.makedirs(out_dir, exist_ok=True)
    
    print(f"Connecting to Kaggle to fetch info from {dataset_name}...")
    
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi()
    api.authenticate()
    
    try:
        files = api.dataset_list_files(dataset_name).files
    except Exception as e:
        print("Kaggle API Error! Ensure kaggle.json is in C:/Users/bsanj/.kaggle/")
        print("Error details:", e)
        return

    target_files = []
    
    for f in files:
        file_name = str(f)
        if not file_name.strip(): continue
        
        if not (file_name.lower().endswith(".mp4") or file_name.lower().endswith(".avi")):
            continue
            
        if re.search(r'(^|/|\\)' + target_folder + r'(/|\\)', file_name, re.IGNORECASE):
            target_files.append(file_name)

    if not target_files:
        print(f"Could not find any videos matching '{target_folder}' in {dataset_name}.")
        return

    print(f"Found {len(target_files)} videos in the {target_folder} category.")
    
    if limit:
        target_files = target_files[:limit]
        print(f"Limiting download to first {limit} videos.")

    for i, file_path in enumerate(target_files):
        print(f"[{i+1}/{len(target_files)}] Downloading: {file_path}")
        
        download_cmd = ["kaggle", "datasets", "download", "-d", dataset_name, "-f", file_path, "-p", "temp_downloads"]
        subprocess.run(download_cmd)
        
    print(f"Moving extracted videos to {out_dir}...")
    
    for zip_file in glob.glob("temp_downloads/*.zip"):
        subprocess.run(["tar", "-xf", zip_file, "-C", "temp_downloads"])
        os.remove(zip_file)
        
    for video in glob.glob("temp_downloads/**/*.*", recursive=True):
        if video.endswith(('.mp4', '.avi')):
            filename = os.path.basename(video)
            shutil.move(video, os.path.join(out_dir, filename))
            
    shutil.rmtree("temp_downloads", ignore_errors=True)
    print("Done! Videos are ready for training.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser("Kaggle Partial Downloader")
    parser.add_argument("--dataset", type=str, default="mohamedmustafa/real-life-violence-situations-dataset", help="Kaggle Dataset string")
    parser.add_argument("--folder", type=str, default="NonViolence", help="The specific class folder to grab")
    parser.add_argument("--out", type=str, default="data/raw/NonFight", help="Output path")
    parser.add_argument("--limit", type=int, default=150, help="Max number of videos to download (saves SSD space)")
    args = parser.parse_args()
    
    download_specific_folder(args.dataset, args.folder, args.out, args.limit)
