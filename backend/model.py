import torch
from monai.networks.nets import SwinUNETR

def get_model():
    # SwinUNETR expects (B, C, H, W) for 2D or (B, C, D, H, W) for 3D
    # We use it for 2D MRI denoising here.
    model = SwinUNETR(
        in_channels=1,
        out_channels=1,
        feature_size=48,
        use_checkpoint=True,
        spatial_dims=2
    )
    return model
