# AI-Based Weightlifting Form Detection and Injury Risk Prediction

A research-grade deep learning system that analyzes weightlifting form in real-time using human pose estimation and LSTM networks to assess movement quality and predict injury risk.

## 🎯 Project Overview

This project combines computer vision, biomechanical analysis, and deep learning to create an intelligent system that can:

- **Detect and analyze human pose** using MediaPipe
- **Extract biomechanically relevant features** from movement patterns
- **Classify form quality** (Good/Fair/Poor) using LSTM networks
- **Predict injury risk** based on movement analysis
- **Provide real-time feedback** for weightlifting exercises

## 🏗️ Project Structure

```
gym-pose-injury-detection/
├── data/                          # Data storage and management
│   ├── raw/                       # Original video files
│   │   ├── squat/                 # Squat exercise videos
│   │   └── deadlift/              # Deadlift exercise videos
│   ├── processed/                 # Processed data
│   │   ├── keypoints/             # Extracted pose keypoints
│   │   └── angles/                # Calculated joint angles
│   ├── annotations/               # Ground truth labels
│   │   └── labels.csv             # Expert annotations
│   └── README.md                  # Data documentation
│
├── src/                           # Source code
│   ├── pose/                      # Pose estimation
│   │   └── mediapipe_pose.py      # MediaPipe pose detection
│   ├── features/                  # Feature engineering
│   │   └── angle_calculation.py   # Joint angle calculations
│   ├── models/                    # Deep learning models
│   │   ├── lstm_model.py          # LSTM architecture
│   │   └── cnn_lstm_model.py      # Hybrid CNN-LSTM model
│   ├── training/                  # Training pipeline
│   │   └── train.py               # Model training script
│   ├── evaluation/                # Model evaluation
│   │   └── metrics.py             # Evaluation metrics
│   ├── realtime/                  # Real-time inference
│   │   └── realtime_inference.py  # Live analysis system
│   └── utils/                     # Utilities
│       └── config.py              # Configuration management
│
├── experiments/                   # Experiment tracking
│   ├── logs/                      # Training logs
│   ├── checkpoints/               # Model checkpoints
│   └── results.csv                # Experiment results
│
├── results/                       # Generated results
│   ├── graphs/                    # Visualizations
│   ├── confusion_matrix.png       # Model performance
│   └── accuracy_plot.png          # Training curves
│
├── paper/                         # Research paper
│   ├── manuscript.pdf             # Final paper
│   ├── ieee_template.tex          # LaTeX template
│   └── figures/                   # Paper figures
│
├── notebooks/                     # Jupyter notebooks
│   └── data_analysis.ipynb        # Exploratory analysis
│
├── requirements.txt               # Python dependencies
├── .gitignore                     # Git ignore rules
├── README.md                      # This file
└── run_pipeline.py                # Main execution script
```

## 🚀 Quick Start

### 1. Environment Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd gym-pose-injury-detection

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Data Preparation

```bash
# Create necessary directories
python -c "from src.utils.config import Config; Config().create_directories()"

# Add your video data to:
# - data/raw/squat/ (squat videos)
# - data/raw/deadlift/ (deadlift videos)

# Create annotations in data/annotations/labels.csv
```

### 3. Basic Usage

```python
# Process a single video
from src.pose.mediapipe_pose import MediaPipePose
from src.features.angle_calculation import AngleCalculator

pose_detector = MediaPipePose()
angle_calculator = AngleCalculator()

# Extract features from video
# (See notebooks/data_analysis.ipynb for detailed examples)
```

### 4. Training a Model

```python
from src.training.train import Trainer

# Initialize trainer
trainer = Trainer(model_type='lstm')

# Train model (after preparing your dataset)
# trainer.train(train_dataset, val_dataset)
```

### 5. Real-time Analysis

```python
from src.realtime.realtime_inference import RealTimeAnalyzer

# Initialize analyzer with trained model
analyzer = RealTimeAnalyzer('experiments/checkpoints/lstm_best.pth')

# Run webcam analysis
analyzer.run_webcam()
```

## 📊 System Components

### 1. Pose Estimation (`src/pose/`)
- **MediaPipe Integration**: Real-time pose detection with 33 body landmarks
- **Keypoint Extraction**: Robust landmark detection and tracking
- **Coordinate Normalization**: Scale-invariant pose representation

### 2. Feature Engineering (`src/features/`)
- **Joint Angle Calculation**: Biomechanically relevant angle measurements
- **Temporal Features**: Movement velocity and acceleration
- **Biomechanical Metrics**: Range of motion, symmetry analysis

### 3. Deep Learning Models (`src/models/`)
- **LSTM Model**: Temporal sequence analysis for movement patterns
- **CNN-LSTM Hybrid**: Spatial-temporal feature learning
- **Attention Mechanisms**: Focus on critical movement phases

### 4. Training Pipeline (`src/training/`)
- **Data Loading**: Efficient batch processing
- **Model Training**: Multi-task learning (form + injury risk)
- **Validation**: Cross-validation and early stopping
- **Checkpointing**: Model saving and resuming

### 5. Evaluation Suite (`src/evaluation/`)
- **Classification Metrics**: Accuracy, precision, recall, F1-score
- **Confusion Matrices**: Detailed error analysis
- **ROC Curves**: Performance visualization
- **Biomechanical Analysis**: Movement pattern insights

### 6. Real-time System (`src/realtime/`)
- **Live Processing**: Webcam input analysis
- **Real-time Feedback**: Instant form assessment
- **Performance Optimization**: Efficient inference pipeline

## 🔬 Research Applications

### Academic Use
- **Biomechanics Research**: Movement pattern analysis
- **Sports Science**: Performance optimization studies
- **Machine Learning**: Temporal sequence modeling
- **Computer Vision**: Pose estimation applications

### Practical Applications
- **Fitness Training**: Real-time form correction
- **Injury Prevention**: Risk assessment and alerts
- **Rehabilitation**: Movement quality monitoring
- **Remote Coaching**: Automated form analysis

## 📈 Getting Started (Beginner Guide)

### What to Start With FIRST

1. **Explore the Data Analysis Notebook**
   ```bash
   jupyter notebook notebooks/data_analysis.ipynb
   ```
   - Understand pose detection basics
   - Learn about joint angle calculations
   - Visualize movement patterns

2. **Test Pose Detection**
   ```python
   from src.pose.mediapipe_pose import MediaPipePose
   
   # Test with your webcam
   pose_detector = MediaPipePose()
   pose_detector.test_webcam()
   ```

3. **Understand the Configuration**
   ```python
   from src.utils.config import create_default_config
   
   # Create and examine default settings
   config = create_default_config()
   print(config)
   ```

### What NOT to Do Initially

❌ **Don't start with model training** - Understand the data first
❌ **Don't modify model architectures** - Use defaults initially  
❌ **Don't collect large datasets** - Start with small samples
❌ **Don't skip data visualization** - Always explore your data first

### Common Beginner Mistakes

1. **Insufficient Data Quality**
   - Poor lighting in videos
   - Inconsistent camera angles
   - Missing ground truth labels

2. **Skipping Data Analysis**
   - Not understanding pose detection limitations
   - Ignoring data distribution
   - Missing outliers and errors

3. **Premature Optimization**
   - Focusing on model complexity too early
   - Ignoring baseline performance
   - Over-engineering solutions

## 🛠️ Development Workflow

### For Research Papers
1. **Literature Review** → `paper/references/`
2. **Data Collection** → `data/raw/`
3. **Exploratory Analysis** → `notebooks/`
4. **Model Development** → `src/models/`
5. **Experiments** → `experiments/`
6. **Results Analysis** → `results/`
7. **Paper Writing** → `paper/`

### For Practical Systems
1. **Requirements Analysis** → `README.md`
2. **Prototype Development** → `src/`
3. **Testing** → `tests/`
4. **Performance Optimization** → `src/realtime/`
5. **Deployment** → `deployment/`

## 📋 Requirements

### Hardware
- **CPU**: Multi-core processor (Intel i5+ or AMD equivalent)
- **RAM**: 8GB minimum, 16GB recommended
- **GPU**: NVIDIA GPU with CUDA support (optional but recommended)
- **Camera**: Webcam for real-time analysis

### Software
- **Python**: 3.8 or higher
- **CUDA**: 11.0+ (for GPU acceleration)
- **FFmpeg**: For video processing

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **MediaPipe Team** for the pose estimation framework
- **PyTorch Community** for the deep learning framework
- **OpenCV Contributors** for computer vision tools
- **Research Community** for biomechanics insights

## 📞 Support

- **Issues**: Use GitHub Issues for bug reports
- **Discussions**: Use GitHub Discussions for questions
- **Email**: [your-email@domain.com] for direct contact

## 🔗 Related Work

- [MediaPipe Pose](https://google.github.io/mediapipe/solutions/pose.html)
- [Human Pose Estimation Papers](https://paperswithcode.com/task/pose-estimation)
- [Sports Analytics Research](https://www.sloansportsconference.com/)

---

**Note**: This is a research project. Always consult with qualified fitness professionals and medical experts for injury prevention and training advice.