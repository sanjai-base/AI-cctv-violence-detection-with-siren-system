import os
import subprocess
import shutil
import glob

def fetch_full_dataset():
    print("Downloading the entire 2.8GB dataset (1000 Fight / 1000 NonFight)...")
    print("This may take 5-15 minutes depending on your internet connection.")
    
    import sys
    import os
    kaggle_bin = os.path.join(os.path.dirname(sys.executable), "kaggle")
    download_cmd = [
        kaggle_bin, "datasets", "download", "-d", 
        "mohamedmustafa/real-life-violence-situations-dataset", 
        "--unzip", "-p", "data/raw_temp"
    ]
    subprocess.run(download_cmd)
    
    print("Download complete! Organizing 300 videos into Fight and NonFight folders...")
    
    os.makedirs("data/raw/Fight", exist_ok=True)
    os.makedirs("data/raw/NonFight", exist_ok=True)
    
    fight_videos = glob.glob("data/raw_temp/**/Violence/*.mp4", recursive=True)
    nonfight_videos = glob.glob("data/raw_temp/**/NonViolence/*.mp4", recursive=True)
    
    for vid in fight_videos[:300]:
        shutil.copy(vid, os.path.join("data/raw/Fight", os.path.basename(vid)))
        
    for vid in nonfight_videos[:300]:
        shutil.copy(vid, os.path.join("data/raw/NonFight", os.path.basename(vid)))
        
    print("Cleaning up the 2.8GB temp folder...")
    shutil.rmtree("data/raw_temp", ignore_errors=True)
    
    print(f"Successfully loaded {len(fight_videos[:300])} Fight videos and {len(nonfight_videos[:300])} NonFight videos!")
    print("You are ready to train! Run: python src/data_prep.py")

if __name__ == "__main__":
    fetch_full_dataset()
