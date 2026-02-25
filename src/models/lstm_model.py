"""
LSTM Model for Temporal Sequence Analysis
Analyzes movement patterns over time for form assessment
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Tuple

class WeightliftingLSTM(nn.Module):
    """
    LSTM model for weightlifting form classification
    Input: Sequence of joint angles over time
    Output: Form quality score and injury risk prediction
    """
    
    def __init__(self, 
                 input_size: int = 6,  # Number of joint angles
                 hidden_size: int = 128,
                 num_layers: int = 2,
                 num_classes: int = 3,  # good, fair, poor
                 dropout: float = 0.2):
        super(WeightliftingLSTM, self).__init__()
        
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # LSTM layers
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0
        )
        
        # Attention mechanism for focusing on important time steps
        self.attention = nn.Linear(hidden_size, 1)
        
        # Classification layers
        self.dropout = nn.Dropout(dropout)
        self.fc_form = nn.Linear(hidden_size, num_classes)  # Form quality
        self.fc_injury = nn.Linear(hidden_size, 2)  # Injury risk (low/high)
        
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass
        Args:
            x: Input tensor of shape (batch_size, sequence_length, input_size)
        Returns:
            form_output: Form quality predictions
            injury_output: Injury risk predictions
        """
        batch_size = x.size(0)
        
        # Initialize hidden state
        h0 = torch.zeros(self.num_layers, batch_size, self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, batch_size, self.hidden_size).to(x.device)
        
        # LSTM forward pass
        lstm_out, _ = self.lstm(x, (h0, c0))
        
        # Apply attention mechanism
        attention_weights = F.softmax(self.attention(lstm_out), dim=1)
        attended_output = torch.sum(attention_weights * lstm_out, dim=1)
        
        # Apply dropout
        attended_output = self.dropout(attended_output)
        
        # Classification outputs
        form_output = self.fc_form(attended_output)
        injury_output = self.fc_injury(attended_output)
        
        return form_output, injury_output
    
    def predict_proba(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """Get probability predictions"""
        self.eval()
        with torch.no_grad():
            form_logits, injury_logits = self.forward(x)
            form_probs = F.softmax(form_logits, dim=1)
            injury_probs = F.softmax(injury_logits, dim=1)
        return form_probs, injury_probs