import torch
import torch.nn as nn
import torchvision.models as models

class CNNLSTM(nn.Module):
    def __init__(self, num_classes=2, hidden_size=256, num_layers=2):
        super(CNNLSTM, self).__init__()

        resnet = models.resnet18(weights='DEFAULT')
        
        modules = list(resnet.children())[:-1] 
        self.cnn = nn.Sequential(*modules)
        
        cnn_out_dim = 512
        
        self.lstm = nn.LSTM(
            input_size=cnn_out_dim,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=0.3
        )

        self.fc = nn.Sequential(
            nn.Linear(hidden_size, 128),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(128, num_classes)
        )

    def forward(self, x):
        x = x.permute(0, 2, 1, 3, 4)
        B, T, C, H, W = x.size()

        c_in = x.reshape(B * T, C, H, W)
        
        c_out = self.cnn(c_in) 
        c_out = c_out.view(B, T, -1) 

        lstm_out, (hn, cn) = self.lstm(c_out)

        last_step_features = lstm_out[:, -1, :] 
        
        out = self.fc(last_step_features) 
        return out

if __name__ == "__main__":
    model = CNNLSTM()
    dummy_input = torch.randn(4, 3, 16, 224, 224) 
    output = model(dummy_input)
    print(f"Output shape (Batch Size, Num Classes): {output.shape}")
