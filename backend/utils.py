import os
import random
import cv2
import torch
import numpy as np
from PIL import Image
from skimage.metrics import peak_signal_noise_ratio as psnr
from skimage.metrics import structural_similarity as ssim

DATASET_ROOT = "/home/rish/pROJECTS/dl3/dataset"
ORIGINAL_DIR = os.path.join(DATASET_ROOT, "OriginalDataset")
AUGMENTED_DIR = os.path.join(DATASET_ROOT, "AugmentedAlzheimerDataset")

CLASSES = ["MildDemented", "ModerateDemented", "NonDemented", "VeryMildDemented"]

def get_random_mri_pair():
    # Pick a random class
    cls = random.choice(CLASSES)
    
    # List files in Augmented (noisy) class dir
    aug_cls_dir = os.path.join(AUGMENTED_DIR, cls)
    aug_files = [f for f in os.listdir(aug_cls_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    if not aug_files:
        return None, None
    
    random_aug_file = random.choice(aug_files)
    
    # Try to find corresponding original file
    # Note: File names might differ slightly, but let's assume they are matched or we pick a random original if not.
    # In some datasets, augmented names include the original name.
    # Let's try to find a match in OriginalDataset/[cls]
    orig_cls_dir = os.path.join(ORIGINAL_DIR, cls)
    orig_files = os.listdir(orig_cls_dir)
    
    # Naive mapping: usually augmented filenames match original or have a prefix
    # Search for a file in OriginalDataset/[cls] that matches most closely
    # For this dataset, let's assume if filename mapping is inconsistent, we try to match by index or random as fallback
    
    orig_path = os.path.join(orig_cls_dir, random_aug_file)
    if os.path.exists(orig_path):
        return os.path.join(aug_cls_dir, random_aug_file), orig_path
    
    # Try removing potential 'aug_' prefix
    clean_name = random_aug_file.replace('aug_', '')
    orig_path_no_prefix = os.path.join(orig_cls_dir, clean_name)
    if os.path.exists(orig_path_no_prefix):
        return os.path.join(aug_cls_dir, random_aug_file), orig_path_no_prefix
        
    # Fallback: pick random from same class
    random_orig_file = random.choice(orig_files)
    return os.path.join(aug_cls_dir, random_aug_file), os.path.join(orig_cls_dir, random_orig_file)

def calculate_metrics(clean, denoised):
    """
    Expects numpy arrays in range [0, 255] (uint8)
    """
    # Ensure they are the same shape for metrics
    if clean.shape != denoised.shape:
        denoised = cv2.resize(denoised, (clean.shape[1], clean.shape[0]))
        
    p = psnr(clean, denoised, data_range=255)
    s = ssim(clean, denoised, data_range=255)
    
    return float(p), float(s)

def preprocess_image(image_path):
    # Load image in grayscale
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        return None
    
    # Resize to 224x224
    img = cv2.resize(img, (224, 224))
    
    # Normalize to [0, 1]
    img = img.astype(np.float32) / 255.0
    
    # Add batch and channel dimensions (B, C, H, W) -> (1, 1, 224, 224)
    tensor = torch.from_numpy(img).unsqueeze(0).unsqueeze(0)
    return tensor

def postprocess_image(tensor):
    # (1, 1, 224, 224) -> (224, 224)
    img = tensor.squeeze().detach().cpu().numpy()
    
    # Clamp to [0, 1]
    img = np.clip(img, 0, 1)
    
    # Scale to [0, 255]
    img = (img * 255.0).astype(np.uint8)
    return img
