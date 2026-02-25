"""
Configuration Management
Centralized configuration for the weightlifting analysis system
"""

import os
import json
import yaml
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Union
from pathlib import Path

@dataclass
class PoseConfig:
    """MediaPipe Pose configuration"""
    min_detection_confidence: float = 0.5
    min_tracking_confidence: float = 0.5
    model_complexity: int = 1  # 0, 1, or 2
    smooth_landmarks: bool = True
    enable_segmentation: bool = False
    smooth_segmentation: bool = True

@dataclass
class ModelConfig:
    """Model architecture configuration"""
    model_type: str = 'lstm'  # 'lstm' or 'cnn_lstm'
    input_size: int = 6  # Number of joint angles
    hidden_size: int = 128
    num_layers: int = 2
    num_classes: int = 3  # good, fair, poor
    dropout: float = 0.2
    sequence_length: int = 60  # Number of frames to analyze

@dataclass
class TrainingConfig:
    """Training configuration"""
    learning_rate: float = 0.001
    weight_decay: float = 1e-5
    batch_size: int = 32
    epochs: int = 100
    early_stopping_patience: int = 10
    validation_split: float = 0.2
    test_split: float = 0.1
    random_seed: int = 42
    
    # Data augmentation
    use_augmentation: bool = True
    noise_std: float = 0.01
    rotation_range: float = 5.0  # degrees
    
    # Checkpointing
    save_best_only: bool = True
    checkpoint_frequency: int = 5  # epochs

@dataclass
class DataConfig:
    """Data processing configuration"""
    # Paths
    raw_data_dir: str = "data/raw"
    processed_data_dir: str = "data/processed"
    annotations_file: str = "data/annotations/labels.csv"
    
    # Video processing
    target_fps: int = 30
    frame_width: int = 640
    frame_height: int = 480
    
    # Pose processing
    normalize_keypoints: bool = True
    filter_confidence: float = 0.5
    interpolate_missing: bool = True
    
    # Exercise types
    exercise_types: List[str] = None
    
    def __post_init__(self):
        if self.exercise_types is None:
            self.exercise_types = ['squat', 'deadlift']

@dataclass
class EvaluationConfig:
    """Evaluation configuration"""
    metrics: List[str] = None
    class_names: List[str] = None
    save_plots: bool = True
    plot_format: str = 'png'
    plot_dpi: int = 300
    
    def __post_init__(self):
        if self.metrics is None:
            self.metrics = ['accuracy', 'precision', 'recall', 'f1', 'auc']
        if self.class_names is None:
            self.class_names = ['Good', 'Fair', 'Poor']

@dataclass
class RealtimeConfig:
    """Real-time inference configuration"""
    camera_id: int = 0
    display_width: int = 1280
    display_height: int = 720
    confidence_threshold: float = 0.7
    buffer_size: int = 60
    
    # Visualization
    show_keypoints: bool = True
    show_angles: bool = True
    show_predictions: bool = True
    show_confidence: bool = True
    
    # Colors (BGR format for OpenCV)
    colors: Dict[str, tuple] = None
    
    def __post_init__(self):
        if self.colors is None:
            self.colors = {
                'good': (0, 255, 0),      # Green
                'fair': (0, 255, 255),    # Yellow
                'poor': (0, 0, 255),      # Red
                'low_risk': (0, 255, 0),  # Green
                'high_risk': (0, 0, 255), # Red
                'keypoints': (255, 0, 0), # Blue
                'connections': (0, 255, 0) # Green
            }

@dataclass
class ExperimentConfig:
    """Experiment tracking configuration"""
    experiment_name: str = "weightlifting_analysis"
    log_dir: str = "experiments/logs"
    checkpoint_dir: str = "experiments/checkpoints"
    results_dir: str = "results"
    
    # Logging
    log_level: str = "INFO"
    log_to_file: bool = True
    log_to_console: bool = True
    
    # Reproducibility
    set_random_seed: bool = True
    deterministic: bool = True

class Config:
    """Main configuration class that combines all sub-configurations"""
    
    def __init__(self, config_path: Optional[str] = None):
        # Initialize with defaults
        self.pose = PoseConfig()
        self.model = ModelConfig()
        self.training = TrainingConfig()
        self.data = DataConfig()
        self.evaluation = EvaluationConfig()
        self.realtime = RealtimeConfig()
        self.experiment = ExperimentConfig()
        
        # Load from file if provided
        if config_path and os.path.exists(config_path):
            self.load_from_file(config_path)
    
    def load_from_file(self, config_path: str):
        """Load configuration from YAML or JSON file"""
        with open(config_path, 'r') as f:
            if config_path.endswith('.yaml') or config_path.endswith('.yml'):
                config_dict = yaml.safe_load(f)
            else:
                config_dict = json.load(f)
        
        # Update configurations
        for section, values in config_dict.items():
            if hasattr(self, section):
                config_obj = getattr(self, section)
                for key, value in values.items():
                    if hasattr(config_obj, key):
                        setattr(config_obj, key, value)
    
    def save_to_file(self, config_path: str):
        """Save configuration to YAML or JSON file"""
        config_dict = {
            'pose': asdict(self.pose),
            'model': asdict(self.model),
            'training': asdict(self.training),
            'data': asdict(self.data),
            'evaluation': asdict(self.evaluation),
            'realtime': asdict(self.realtime),
            'experiment': asdict(self.experiment)
        }
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        
        with open(config_path, 'w') as f:
            if config_path.endswith('.yaml') or config_path.endswith('.yml'):
                yaml.dump(config_dict, f, default_flow_style=False, indent=2)
            else:
                json.dump(config_dict, f, indent=2)
    
    def get_paths(self) -> Dict[str, str]:
        """Get all important paths"""
        return {
            'raw_data': self.data.raw_data_dir,
            'processed_data': self.data.processed_data_dir,
            'annotations': self.data.annotations_file,
            'logs': self.experiment.log_dir,
            'checkpoints': self.experiment.checkpoint_dir,
            'results': self.experiment.results_dir
        }
    
    def create_directories(self):
        """Create all necessary directories"""
        paths = self.get_paths()
        for path in paths.values():
            os.makedirs(path, exist_ok=True)
            
        # Create subdirectories for raw data
        for exercise in self.data.exercise_types:
            exercise_dir = os.path.join(self.data.raw_data_dir, exercise)
            os.makedirs(exercise_dir, exist_ok=True)
        
        # Create subdirectories for processed data
        processed_subdirs = ['keypoints', 'angles']
        for subdir in processed_subdirs:
            subdir_path = os.path.join(self.data.processed_data_dir, subdir)
            os.makedirs(subdir_path, exist_ok=True)
        
        # Create results subdirectories
        results_subdirs = ['graphs', 'reports', 'videos']
        for subdir in results_subdirs:
            subdir_path = os.path.join(self.experiment.results_dir, subdir)
            os.makedirs(subdir_path, exist_ok=True)
    
    def validate(self) -> List[str]:
        """Validate configuration and return list of issues"""
        issues = []
        
        # Validate model config
        if self.model.model_type not in ['lstm', 'cnn_lstm']:
            issues.append(f"Invalid model_type: {self.model.model_type}")
        
        if self.model.sequence_length <= 0:
            issues.append("sequence_length must be positive")
        
        # Validate training config
        if self.training.learning_rate <= 0:
            issues.append("learning_rate must be positive")
        
        if not 0 < self.training.validation_split < 1:
            issues.append("validation_split must be between 0 and 1")
        
        # Validate data config
        if self.data.target_fps <= 0:
            issues.append("target_fps must be positive")
        
        # Validate paths exist (for loading)
        critical_paths = [self.data.raw_data_dir, self.data.processed_data_dir]
        for path in critical_paths:
            if not os.path.exists(path):
                issues.append(f"Path does not exist: {path}")
        
        return issues
    
    def __str__(self) -> str:
        """String representation of configuration"""
        config_dict = {
            'pose': asdict(self.pose),
            'model': asdict(self.model),
            'training': asdict(self.training),
            'data': asdict(self.data),
            'evaluation': asdict(self.evaluation),
            'realtime': asdict(self.realtime),
            'experiment': asdict(self.experiment)
        }
        return json.dumps(config_dict, indent=2)

# Global configuration instance
_global_config = None

def get_config(config_path: Optional[str] = None) -> Config:
    """Get global configuration instance"""
    global _global_config
    if _global_config is None:
        _global_config = Config(config_path)
    return _global_config

def set_config(config: Config):
    """Set global configuration instance"""
    global _global_config
    _global_config = config

# Utility functions
def create_default_config(save_path: str = "config.yaml"):
    """Create and save default configuration"""
    config = Config()
    config.save_to_file(save_path)
    print(f"Default configuration saved to {save_path}")
    return config

def load_config(config_path: str) -> Config:
    """Load configuration from file"""
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    config = Config(config_path)
    
    # Validate configuration
    issues = config.validate()
    if issues:
        print("Configuration validation issues:")
        for issue in issues:
            print(f"  - {issue}")
    
    return config

# Example usage and testing
if __name__ == "__main__":
    # Create default configuration
    config = create_default_config("config.yaml")
    
    # Print configuration
    print("Default Configuration:")
    print(config)
    
    # Create directories
    config.create_directories()
    print("Directories created successfully")
    
    # Validate configuration
    issues = config.validate()
    if issues:
        print("Validation issues found:")
        for issue in issues:
            print(f"  - {issue}")
    else:
        print("Configuration is valid")