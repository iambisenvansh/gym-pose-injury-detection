"""
Training Pipeline for Weightlifting Form Detection Models
Handles data loading, model training, validation, and checkpointing
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import os
import json
from typing import Dict, Tuple, List

# Import our models
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from models.lstm_model import WeightliftingLSTM
from models.cnn_lstm_model import CNNLSTMModel

class WeightliftingDataset(Dataset):
    """Custom dataset for weightlifting pose sequences"""
    
    def __init__(self, sequences: List[np.ndarray], labels: List[Dict]):
        self.sequences = sequences
        self.labels = labels
    
    def __len__(self):
        return len(self.sequences)
    
    def __getitem__(self, idx):
        sequence = torch.FloatTensor(self.sequences[idx])
        form_label = torch.LongTensor([self.labels[idx]['form_quality']])
        injury_label = torch.LongTensor([self.labels[idx]['injury_risk']])
        
        return sequence, form_label, injury_label

class Trainer:
    """Training manager for weightlifting models"""
    
    def __init__(self, model_type: str = 'lstm', config: Dict = None):
        self.model_type = model_type
        self.config = config or self.get_default_config()
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Initialize model
        self.model = self.create_model()
        self.model.to(self.device)
        
        # Loss functions
        self.form_criterion = nn.CrossEntropyLoss()
        self.injury_criterion = nn.CrossEntropyLoss()
        
        # Optimizer
        self.optimizer = optim.Adam(
            self.model.parameters(), 
            lr=self.config['learning_rate'],
            weight_decay=self.config['weight_decay']
        )
        
        # Learning rate scheduler
        self.scheduler = optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizer, mode='min', patience=5, factor=0.5
        )
        
        # Training history
        self.history = {
            'train_loss': [],
            'val_loss': [],
            'train_acc': [],
            'val_acc': []
        }
    
    def get_default_config(self) -> Dict:
        """Default training configuration"""
        return {
            'learning_rate': 0.001,
            'weight_decay': 1e-5,
            'batch_size': 32,
            'epochs': 100,
            'early_stopping_patience': 10,
            'checkpoint_dir': 'experiments/checkpoints'
        }
    
    def create_model(self):
        """Create model based on type"""
        if self.model_type == 'lstm':
            return WeightliftingLSTM(
                input_size=6,  # Joint angles
                hidden_size=128,
                num_layers=2,
                num_classes=3
            )
        elif self.model_type == 'cnn_lstm':
            return CNNLSTMModel(
                sequence_length=60,
                num_keypoints=33,
                cnn_channels=64,
                lstm_hidden=128
            )
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
    
    def train_epoch(self, dataloader: DataLoader) -> Tuple[float, float]:
        """Train for one epoch"""
        self.model.train()
        total_loss = 0
        correct_predictions = 0
        total_samples = 0
        
        for batch_idx, (sequences, form_labels, injury_labels) in enumerate(dataloader):
            sequences = sequences.to(self.device)
            form_labels = form_labels.squeeze().to(self.device)
            injury_labels = injury_labels.squeeze().to(self.device)
            
            # Forward pass
            self.optimizer.zero_grad()
            form_output, injury_output = self.model(sequences)
            
            # Calculate losses
            form_loss = self.form_criterion(form_output, form_labels)
            injury_loss = self.injury_criterion(injury_output, injury_labels)
            total_loss_batch = form_loss + injury_loss
            
            # Backward pass
            total_loss_batch.backward()
            self.optimizer.step()
            
            # Statistics
            total_loss += total_loss_batch.item()
            _, predicted = torch.max(form_output.data, 1)
            correct_predictions += (predicted == form_labels).sum().item()
            total_samples += form_labels.size(0)
        
        avg_loss = total_loss / len(dataloader)
        accuracy = correct_predictions / total_samples
        
        return avg_loss, accuracy
    
    def validate(self, dataloader: DataLoader) -> Tuple[float, float]:
        """Validate model"""
        self.model.eval()
        total_loss = 0
        correct_predictions = 0
        total_samples = 0
        
        with torch.no_grad():
            for sequences, form_labels, injury_labels in dataloader:
                sequences = sequences.to(self.device)
                form_labels = form_labels.squeeze().to(self.device)
                injury_labels = injury_labels.squeeze().to(self.device)
                
                form_output, injury_output = self.model(sequences)
                
                form_loss = self.form_criterion(form_output, form_labels)
                injury_loss = self.injury_criterion(injury_output, injury_labels)
                total_loss += (form_loss + injury_loss).item()
                
                _, predicted = torch.max(form_output.data, 1)
                correct_predictions += (predicted == form_labels).sum().item()
                total_samples += form_labels.size(0)
        
        avg_loss = total_loss / len(dataloader)
        accuracy = correct_predictions / total_samples
        
        return avg_loss, accuracy
    
    def train(self, train_dataset: Dataset, val_dataset: Dataset):
        """Full training loop"""
        train_loader = DataLoader(
            train_dataset, 
            batch_size=self.config['batch_size'], 
            shuffle=True
        )
        val_loader = DataLoader(
            val_dataset, 
            batch_size=self.config['batch_size'], 
            shuffle=False
        )
        
        best_val_loss = float('inf')
        patience_counter = 0
        
        for epoch in range(self.config['epochs']):
            # Training
            train_loss, train_acc = self.train_epoch(train_loader)
            
            # Validation
            val_loss, val_acc = self.validate(val_loader)
            
            # Update learning rate
            self.scheduler.step(val_loss)
            
            # Save history
            self.history['train_loss'].append(train_loss)
            self.history['val_loss'].append(val_loss)
            self.history['train_acc'].append(train_acc)
            self.history['val_acc'].append(val_acc)
            
            print(f'Epoch {epoch+1}/{self.config["epochs"]}:')
            print(f'Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}')
            print(f'Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.4f}')
            print('-' * 50)
            
            # Early stopping and checkpointing
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                patience_counter = 0
                self.save_checkpoint(epoch, val_loss)
            else:
                patience_counter += 1
                
            if patience_counter >= self.config['early_stopping_patience']:
                print(f'Early stopping at epoch {epoch+1}')
                break
    
    def save_checkpoint(self, epoch: int, val_loss: float):
        """Save model checkpoint"""
        os.makedirs(self.config['checkpoint_dir'], exist_ok=True)
        
        checkpoint = {
            'epoch': epoch,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'val_loss': val_loss,
            'config': self.config,
            'history': self.history
        }
        
        checkpoint_path = os.path.join(
            self.config['checkpoint_dir'], 
            f'{self.model_type}_best.pth'
        )
        torch.save(checkpoint, checkpoint_path)
        print(f'Checkpoint saved: {checkpoint_path}')

if __name__ == "__main__":
    # Example usage
    print("Training script ready. Load your data and call trainer.train()")
    print("Example:")
    print("trainer = Trainer(model_type='lstm')")
    print("trainer.train(train_dataset, val_dataset)")