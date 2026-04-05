import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from monai.losses import SSIMLoss
from model import get_model
from utils import get_random_mri_pair, preprocess_image, postprocess_image, CLASSES

class MRIDenoisingDataset(Dataset):
    def __init__(self, root_dir, mode="train"):
        self.root_dir = root_dir
        self.samples = []
        # Fallback to adding noise to originals if augmented match isn't clear
        for cls in CLASSES:
            orig_cls_dir = os.path.join(root_dir, "OriginalDataset", cls)
            if os.path.exists(orig_cls_dir):
                files = os.listdir(orig_cls_dir)
                for f in files[:500]: # More samples
                    self.samples.append(os.path.join(orig_cls_dir, f))

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        orig_path = self.samples[idx]
        clean_tensor = preprocess_image(orig_path).squeeze(0)
        
        # Add synthetic noise (Gaussian + Speckle)
        noise = torch.randn_like(clean_tensor) * 0.1
        noisy_tensor = clean_tensor + noise
        noisy_tensor = torch.clamp(noisy_tensor, 0, 1)
        
        return noisy_tensor, clean_tensor

def train():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = get_model().to(device)
    
    dataset = MRIDenoisingDataset("/home/rish/pROJECTS/dl3/dataset")
    dataloader = DataLoader(dataset, batch_size=4, shuffle=True)
    
    # Loss: L1 + SSIM
    l1_loss = nn.L1Loss()
    ssim_loss = SSIMLoss(spatial_dims=2)
    
    optimizer = optim.Adam(model.parameters(), lr=1e-4)
    
    lambda1 = 1.0
    lambda2 = 0.5
    
    print(f"Starting training on {device}...")
    model.train()
    
    for epoch in range(1): # Single epoch for demo
        for i, (noisy, clean) in enumerate(dataloader):
            noisy, clean = noisy.to(device), clean.to(device)
            
            optimizer.zero_grad()
            output = model(noisy)
            
            loss = lambda1 * l1_loss(output, clean) + lambda2 * (1 - ssim_loss(output, clean))
            
            loss.backward()
            optimizer.step()
            
            if i % 10 == 0:
                print(f"Batch {i}, Loss: {loss.item():.4f}")
            
            if i >= 20: # Stop early for demo
                break
                
    torch.save(model.state_dict(), "model.pth")
    print("Pre-trained weights saved to model.pth")

if __name__ == "__main__":
    train()
