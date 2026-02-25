#!/usr/bin/env python3
"""
Main Pipeline Runner for Weightlifting Form Detection System
Orchestrates the complete workflow from data processing to model training and evaluation
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from typing import Optional, Dict, Any

# Add src to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from utils.config import Config, get_config, create_default_config
from training.train import Trainer
from evaluation.metrics import ModelEvaluator
from realtime.realtime_inference import RealTimeAnalyzer

def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('pipeline.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)

def setup_environment(config: Config) -> None:
    """Setup project environment and directories"""
    logger = logging.getLogger(__name__)
    
    logger.info("Setting up project environment...")
    
    # Create necessary directories
    config.create_directories()
    logger.info("Created project directories")
    
    # Validate configuration
    issues = config.validate()
    if issues:
        logger.warning("Configuration validation issues found:")
        for issue in issues:
            logger.warning(f"  - {issue}")
    else:
        logger.info("Configuration validation passed")

def process_data(config: Config) -> Dict[str, Any]:
    """Process raw data and extract features"""
    logger = logging.getLogger(__name__)
    
    logger.info("Starting data processing...")
    
    # Check if raw data exists
    raw_data_path = Path(config.data.raw_data_dir)
    if not raw_data_path.exists() or not any(raw_data_path.iterdir()):
        logger.error(f"No raw data found in {raw_data_path}")
        logger.error("Please add video files to the data/raw/ directory")
        return {"status": "error", "message": "No raw data found"}
    
    # TODO: Implement data processing pipeline
    # This would include:
    # 1. Video loading and preprocessing
    # 2. Pose detection and keypoint extraction
    # 3. Joint angle calculation
    # 4. Feature sequence generation
    # 5. Data augmentation (if enabled)
    
    logger.info("Data processing pipeline not yet implemented")
    logger.info("Please run the data processing steps manually:")
    logger.info("1. Add videos to data/raw/squat/ and data/raw/deadlift/")
    logger.info("2. Create annotations in data/annotations/labels.csv")
    logger.info("3. Use notebooks/data_analysis.ipynb for exploration")
    
    return {"status": "pending", "message": "Manual data processing required"}

def train_model(config: Config, model_type: str = "lstm") -> Dict[str, Any]:
    """Train the specified model"""
    logger = logging.getLogger(__name__)
    
    logger.info(f"Starting model training: {model_type}")
    
    try:
        # Initialize trainer
        trainer = Trainer(model_type=model_type, config=config.training.__dict__)
        
        # TODO: Load actual datasets
        # For now, we'll just initialize the trainer
        logger.info("Trainer initialized successfully")
        logger.info("To train the model, you need to:")
        logger.info("1. Prepare your dataset using the data processing pipeline")
        logger.info("2. Call trainer.train(train_dataset, val_dataset)")
        
        return {"status": "ready", "trainer": trainer}
        
    except Exception as e:
        logger.error(f"Error during model training: {str(e)}")
        return {"status": "error", "message": str(e)}

def evaluate_model(config: Config, model_path: str) -> Dict[str, Any]:
    """Evaluate trained model"""
    logger = logging.getLogger(__name__)
    
    logger.info(f"Evaluating model: {model_path}")
    
    if not os.path.exists(model_path):
        logger.error(f"Model file not found: {model_path}")
        return {"status": "error", "message": "Model file not found"}
    
    try:
        # Initialize evaluator
        evaluator = ModelEvaluator(config.evaluation.class_names)
        
        # TODO: Load test dataset and run evaluation
        logger.info("Model evaluator initialized")
        logger.info("To evaluate the model, you need to:")
        logger.info("1. Load your test dataset")
        logger.info("2. Run model inference on test data")
        logger.info("3. Call evaluator.evaluate_classification(y_true, y_pred)")
        
        return {"status": "ready", "evaluator": evaluator}
        
    except Exception as e:
        logger.error(f"Error during model evaluation: {str(e)}")
        return {"status": "error", "message": str(e)}

def run_realtime_analysis(config: Config, model_path: str) -> Dict[str, Any]:
    """Run real-time analysis"""
    logger = logging.getLogger(__name__)
    
    logger.info("Starting real-time analysis...")
    
    if not os.path.exists(model_path):
        logger.error(f"Model file not found: {model_path}")
        return {"status": "error", "message": "Model file not found"}
    
    try:
        # Initialize real-time analyzer
        analyzer = RealTimeAnalyzer(
            model_path=model_path,
            sequence_length=config.model.sequence_length,
            confidence_threshold=config.realtime.confidence_threshold
        )
        
        # Run webcam analysis
        logger.info("Starting webcam analysis...")
        analyzer.run_webcam(camera_id=config.realtime.camera_id)
        
        return {"status": "completed"}
        
    except Exception as e:
        logger.error(f"Error during real-time analysis: {str(e)}")
        return {"status": "error", "message": str(e)}

def main():
    """Main pipeline execution"""
    parser = argparse.ArgumentParser(
        description="Weightlifting Form Detection Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_pipeline.py --setup                    # Setup environment
  python run_pipeline.py --process-data             # Process raw data
  python run_pipeline.py --train lstm               # Train LSTM model
  python run_pipeline.py --evaluate model.pth       # Evaluate model
  python run_pipeline.py --realtime model.pth       # Run real-time analysis
  python run_pipeline.py --full-pipeline            # Run complete pipeline
        """
    )
    
    # Configuration
    parser.add_argument('--config', type=str, default=None,
                       help='Path to configuration file')
    parser.add_argument('--create-config', action='store_true',
                       help='Create default configuration file')
    
    # Pipeline stages
    parser.add_argument('--setup', action='store_true',
                       help='Setup project environment')
    parser.add_argument('--process-data', action='store_true',
                       help='Process raw data and extract features')
    parser.add_argument('--train', type=str, choices=['lstm', 'cnn_lstm'],
                       help='Train specified model type')
    parser.add_argument('--evaluate', type=str, metavar='MODEL_PATH',
                       help='Evaluate trained model')
    parser.add_argument('--realtime', type=str, metavar='MODEL_PATH',
                       help='Run real-time analysis with trained model')
    parser.add_argument('--full-pipeline', action='store_true',
                       help='Run complete pipeline (setup → process → train → evaluate)')
    
    # Options
    parser.add_argument('--log-level', type=str, default='INFO',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       help='Logging level')
    
    args = parser.parse_args()
    
    # Setup logging
    logger = setup_logging(args.log_level)
    logger.info("Starting Weightlifting Form Detection Pipeline")
    
    # Create default config if requested
    if args.create_config:
        config_path = "config.yaml"
        create_default_config(config_path)
        logger.info(f"Default configuration created: {config_path}")
        return
    
    # Load configuration
    try:
        if args.config and os.path.exists(args.config):
            config = Config(args.config)
            logger.info(f"Loaded configuration from: {args.config}")
        else:
            config = Config()
            logger.info("Using default configuration")
    except Exception as e:
        logger.error(f"Error loading configuration: {str(e)}")
        return
    
    # Execute requested operations
    try:
        if args.setup or args.full_pipeline:
            setup_environment(config)
        
        if args.process_data or args.full_pipeline:
            result = process_data(config)
            if result["status"] == "error":
                logger.error("Data processing failed, stopping pipeline")
                return
        
        if args.train or args.full_pipeline:
            model_type = args.train or "lstm"
            result = train_model(config, model_type)
            if result["status"] == "error":
                logger.error("Model training failed, stopping pipeline")
                return
        
        if args.evaluate:
            result = evaluate_model(config, args.evaluate)
            if result["status"] == "error":
                logger.error("Model evaluation failed")
                return
        
        if args.realtime:
            result = run_realtime_analysis(config, args.realtime)
            if result["status"] == "error":
                logger.error("Real-time analysis failed")
                return
        
        # If no specific action requested, show help
        if not any([args.setup, args.process_data, args.train, args.evaluate, 
                   args.realtime, args.full_pipeline, args.create_config]):
            parser.print_help()
            logger.info("No action specified. Use --help for available options.")
    
    except KeyboardInterrupt:
        logger.info("Pipeline interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise
    
    logger.info("Pipeline execution completed")

if __name__ == "__main__":
    main()