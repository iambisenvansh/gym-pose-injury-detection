"""
CNN-LSTM Hybrid Model
Combines spatial feature extraction (CNN) with temporal modeling (LSTM)
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Tuple

class CNNLSTMModel(nn.Module):
    """
    Hybrid CNN-LSTM model for advanced pose analysis
    CNN extracts spatial features from pose keypoints
    LSTM models temporal dependencies
    """
    
    def __init__(self,
                 sequence_length: int = 60,  # Number of frames
                 num_keypoints: int = 33,    # MediaPipe pose keypoints
                 cnn_channels: int = 64,
                 lstm_hidden: int = 128,
                 num_classes: int = 3):
        super(CNNLSTMModel, self).__init__()
        
        self.sequence_length = sequence_length
        self.num_keypoints = num_keypoints
        
        # CNN for spatial feature extraction
        # Input: (batch, sequence, keypoints, 2) -> (batch, sequence, features)
        self.conv1d_1 = nn.Conv1d(2, cnn_channels, kernel_size=3, padding=1)
        self.conv1d_2 = nn.Conv1d(cnn_channels, cnn_channels, kernel_size=3, padding=1)
        self.pool = nn.AdaptiveAvgPool1d(1)
        
        # Batch normalization
        self.bn1 = nn.BatchNorm1d(cnn_channels)
        self.bn2 = nn.BatchNorm1d(cnn_channels)
        
        # LSTM for temporal modeling
        self.lstm = nn.LSTM(
            input_size=cnn_channels,
            hidden_size=lstm_hidden,
            num_layers=2,
            batch_first=True,
            dropout=0.2
        )
        
        # Attention mechanism
        self.attention = nn.MultiheadAttention(
            embed_dim=lstm_hidden,
            num_heads=8,
            batch_first=True
        )
        
        # Classification heads
        self.dropout = nn.Dropout(0.3)
        self.fc_form = nn.Linear(lstm_hidden, num_classes)
        self.fc_injury = nn.Linear(lstm_hidden, 2)
        
    def extract_spatial_features(self, x: torch.Tensor) -> torch.Tensor:
        """
        Extract spatial features from pose keypoints using CNN
        Args:
            x: (batch_size, sequence_length, num_keypoints, 2)
        Returns:
            features: (batch_size, sequence_length, cnn_channels)
        """
        batch_size, seq_len, num_kp, coords = x.shape
        
        # Reshape for CNN processing
        x = x.view(batch_size * seq_len, coords, num_kp)  # (B*T, 2, 33)
        
        # Apply CNN layers
        x = F.relu(self.bn1(self.conv1d_1(x)))
        x = F.relu(self.bn2(self.conv1d_2(x)))
        
        # Global average pooling
        x = self.pool(x).squeeze(-1)  # (B*T, cnn_channels)
        
        # Reshape back to sequence format
        x = x.view(batch_size, seq_len, -1)  # (B, T, cnn_channels)
        
        return x
    
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass
        Args:
            x: (batch_size, sequence_length, num_keypoints, 2)
        """
        # Extract spatial features
        spatial_features = self.extract_spatial_features(x)
        
        # LSTM temporal modeling
        lstm_out, _ = self.lstm(spatial_features)
        
        # Self-attention for important time steps
        attended_out, _ = self.attention(lstm_out, lstm_out, lstm_out)
        
        # Use last time step for classification
        final_features = attended_out[:, -1, :]
        final_features = self.dropout(final_features)
        
        # Classification outputs
        form_output = self.fc_form(final_features)
        injury_output = self.fc_injury(final_features)
        
        return form_output, injury_output