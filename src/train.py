import torch
import torch.nn as nn
import torch.optim as optim
from tqdm import tqdm
import os
import yaml
from logger import setup_logger
from data_prep import get_dataloaders
from models.architecture import CNNLSTM

def train_model(config_path="configs/config.yaml"):
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)
        
    logger = setup_logger(config)
    logger.info("Initializing Training Process...")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info(f"Using device: {device}")

    batch_size = 4
    epochs = 10
    learning_rate = 1e-4
    frames_dir = config['dataset']['processed_frames_dir']
    
    if not os.path.exists(frames_dir):
        logger.error(f"Frames directory not found at {frames_dir}. Run data prep first.")
        return

    train_loader, val_loader = get_dataloaders(
        frames_dir, 
        batch_size=batch_size, 
        seq_length=config['classifier']['sequence_length']
    )
    
    if not train_loader:
        logger.error("No data found in loaders. Exiting training.")
        return

    model = CNNLSTM().to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    best_val_loss = float('inf')
    save_path = config['classifier'].get('model_path', 'models/weights/violence_classifier.pth')
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    for epoch in range(epochs):
        model.train()
        train_loss = 0.0
        correct_train = 0
        total_train = 0

        logger.info(f"Epoch {epoch+1}/{epochs}")
        
        loop = tqdm(train_loader, desc="Training")
        for inputs, labels in loop:
            inputs, labels = inputs.to(device), labels.to(device)

            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            
            loss.backward()
            optimizer.step()

            train_loss += loss.item() * inputs.size(0)
            _, predicted = torch.max(outputs.data, 1)
            total_train += labels.size(0)
            correct_train += (predicted == labels).sum().item()
            
            loop.set_postfix(loss=loss.item())

        avg_train_loss = train_loss / total_train
        train_acc = 100 * correct_train / total_train

        model.eval()
        val_loss = 0.0
        correct_val = 0
        total_val = 0

        with torch.no_grad():
            for inputs, labels in val_loader:
                inputs, labels = inputs.to(device), labels.to(device)
                outputs = model(inputs)
                loss = criterion(outputs, labels)

                val_loss += loss.item() * inputs.size(0)
                _, predicted = torch.max(outputs.data, 1)
                total_val += labels.size(0)
                correct_val += (predicted == labels).sum().item()

        avg_val_loss = val_loss / total_val
        val_acc = 100 * correct_val / total_val

        logger.info(f"Train Loss: {avg_train_loss:.4f} | Train Acc: {train_acc:.2f}% | Val Loss: {avg_val_loss:.4f} | Val Acc: {val_acc:.2f}%")

        if avg_val_loss < best_val_loss:
            best_val_loss = avg_val_loss
            torch.save(model.state_dict(), save_path)
            logger.info(f"Saved new best model to {save_path}")

    logger.info("Training Complete.")

if __name__ == "__main__":
    import yaml
    train_model()
