"""
Evaluation Metrics for Weightlifting Form Detection
Research-grade metrics for model performance assessment
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, roc_auc_score, roc_curve
)
from sklearn.preprocessing import label_binarize
import torch
from typing import Dict, List, Tuple, Optional

class ModelEvaluator:
    """Comprehensive evaluation suite for weightlifting models"""
    
    def __init__(self, class_names: List[str] = None):
        self.class_names = class_names or ['Good', 'Fair', 'Poor']
        self.results = {}
    
    def evaluate_classification(self, 
                              y_true: np.ndarray, 
                              y_pred: np.ndarray, 
                              y_proba: Optional[np.ndarray] = None,
                              task_name: str = 'form_quality') -> Dict:
        """
        Comprehensive classification evaluation
        
        Args:
            y_true: Ground truth labels
            y_pred: Predicted labels
            y_proba: Prediction probabilities (optional)
            task_name: Name of the classification task
        
        Returns:
            Dictionary of evaluation metrics
        """
        metrics = {}
        
        # Basic metrics
        metrics['accuracy'] = accuracy_score(y_true, y_pred)
        metrics['precision_macro'] = precision_score(y_true, y_pred, average='macro')
        metrics['recall_macro'] = recall_score(y_true, y_pred, average='macro')
        metrics['f1_macro'] = f1_score(y_true, y_pred, average='macro')
        
        # Per-class metrics
        precision_per_class = precision_score(y_true, y_pred, average=None)
        recall_per_class = recall_score(y_true, y_pred, average=None)
        f1_per_class = f1_score(y_true, y_pred, average=None)
        
        for i, class_name in enumerate(self.class_names):
            metrics[f'precision_{class_name.lower()}'] = precision_per_class[i]
            metrics[f'recall_{class_name.lower()}'] = recall_per_class[i]
            metrics[f'f1_{class_name.lower()}'] = f1_per_class[i]
        
        # Confusion matrix
        cm = confusion_matrix(y_true, y_pred)
        metrics['confusion_matrix'] = cm
        
        # AUC-ROC for multiclass (if probabilities available)
        if y_proba is not None and len(self.class_names) > 2:
            y_true_bin = label_binarize(y_true, classes=range(len(self.class_names)))
            try:
                auc_scores = []
                for i in range(len(self.class_names)):
                    auc = roc_auc_score(y_true_bin[:, i], y_proba[:, i])
                    auc_scores.append(auc)
                    metrics[f'auc_{self.class_names[i].lower()}'] = auc
                metrics['auc_macro'] = np.mean(auc_scores)
            except ValueError:
                print("Warning: Could not calculate AUC scores")
        
        # Classification report
        metrics['classification_report'] = classification_report(
            y_true, y_pred, target_names=self.class_names, output_dict=True
        )
        
        self.results[task_name] = metrics
        return metrics
    
    def plot_confusion_matrix(self, 
                            y_true: np.ndarray, 
                            y_pred: np.ndarray,
                            task_name: str = 'Form Quality',
                            save_path: Optional[str] = None) -> plt.Figure:
        """Plot confusion matrix"""
        cm = confusion_matrix(y_true, y_pred)
        
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                   xticklabels=self.class_names,
                   yticklabels=self.class_names)
        plt.title(f'Confusion Matrix - {task_name}')
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return plt.gcf()
    
    def plot_roc_curves(self, 
                       y_true: np.ndarray, 
                       y_proba: np.ndarray,
                       task_name: str = 'Form Quality',
                       save_path: Optional[str] = None) -> plt.Figure:
        """Plot ROC curves for multiclass classification"""
        if len(self.class_names) == 2:
            # Binary classification
            fpr, tpr, _ = roc_curve(y_true, y_proba[:, 1])
            auc = roc_auc_score(y_true, y_proba[:, 1])
            
            plt.figure(figsize=(8, 6))
            plt.plot(fpr, tpr, label=f'ROC Curve (AUC = {auc:.3f})')
            plt.plot([0, 1], [0, 1], 'k--', label='Random')
            plt.xlabel('False Positive Rate')
            plt.ylabel('True Positive Rate')
            plt.title(f'ROC Curve - {task_name}')
            plt.legend()
        else:
            # Multiclass classification
            y_true_bin = label_binarize(y_true, classes=range(len(self.class_names)))
            
            plt.figure(figsize=(10, 8))
            for i, class_name in enumerate(self.class_names):
                fpr, tpr, _ = roc_curve(y_true_bin[:, i], y_proba[:, i])
                auc = roc_auc_score(y_true_bin[:, i], y_proba[:, i])
                plt.plot(fpr, tpr, label=f'{class_name} (AUC = {auc:.3f})')
            
            plt.plot([0, 1], [0, 1], 'k--', label='Random')
            plt.xlabel('False Positive Rate')
            plt.ylabel('True Positive Rate')
            plt.title(f'ROC Curves - {task_name}')
            plt.legend()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return plt.gcf()
    
    def plot_training_history(self, 
                            history: Dict,
                            save_path: Optional[str] = None) -> plt.Figure:
        """Plot training and validation curves"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))
        
        # Loss curves
        ax1.plot(history['train_loss'], label='Training Loss')
        ax1.plot(history['val_loss'], label='Validation Loss')
        ax1.set_title('Model Loss')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Loss')
        ax1.legend()
        ax1.grid(True)
        
        # Accuracy curves
        ax2.plot(history['train_acc'], label='Training Accuracy')
        ax2.plot(history['val_acc'], label='Validation Accuracy')
        ax2.set_title('Model Accuracy')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Accuracy')
        ax2.legend()
        ax2.grid(True)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig
    
    def generate_report(self, save_path: Optional[str] = None) -> str:
        """Generate comprehensive evaluation report"""
        report = "# Model Evaluation Report\n\n"
        
        for task_name, metrics in self.results.items():
            report += f"## {task_name.replace('_', ' ').title()}\n\n"
            
            # Overall metrics
            report += "### Overall Performance\n"
            report += f"- **Accuracy**: {metrics['accuracy']:.4f}\n"
            report += f"- **Precision (Macro)**: {metrics['precision_macro']:.4f}\n"
            report += f"- **Recall (Macro)**: {metrics['recall_macro']:.4f}\n"
            report += f"- **F1-Score (Macro)**: {metrics['f1_macro']:.4f}\n\n"
            
            # Per-class metrics
            report += "### Per-Class Performance\n"
            for class_name in self.class_names:
                class_key = class_name.lower()
                if f'precision_{class_key}' in metrics:
                    report += f"**{class_name}**:\n"
                    report += f"- Precision: {metrics[f'precision_{class_key}']:.4f}\n"
                    report += f"- Recall: {metrics[f'recall_{class_key}']:.4f}\n"
                    report += f"- F1-Score: {metrics[f'f1_{class_key}']:.4f}\n\n"
            
            # AUC scores if available
            if 'auc_macro' in metrics:
                report += "### AUC Scores\n"
                report += f"- **Macro AUC**: {metrics['auc_macro']:.4f}\n"
                for class_name in self.class_names:
                    class_key = class_name.lower()
                    if f'auc_{class_key}' in metrics:
                        report += f"- {class_name} AUC: {metrics[f'auc_{class_key}']:.4f}\n"
                report += "\n"
        
        if save_path:
            with open(save_path, 'w') as f:
                f.write(report)
        
        return report
    
    def biomechanical_analysis(self, 
                             angle_sequences: np.ndarray,
                             predictions: np.ndarray,
                             exercise_type: str = 'squat') -> Dict:
        """
        Analyze biomechanical patterns in relation to form quality
        
        Args:
            angle_sequences: Joint angle time series (n_samples, sequence_length, n_angles)
            predictions: Form quality predictions
            exercise_type: Type of exercise being analyzed
        
        Returns:
            Dictionary of biomechanical insights
        """
        analysis = {}
        
        # Separate sequences by predicted form quality
        good_form = angle_sequences[predictions == 0]  # Assuming 0 = good
        poor_form = angle_sequences[predictions == 2]  # Assuming 2 = poor
        
        if len(good_form) > 0 and len(poor_form) > 0:
            # Calculate mean angle patterns
            good_mean = np.mean(good_form, axis=0)
            poor_mean = np.mean(poor_form, axis=0)
            
            # Calculate differences
            angle_diff = np.abs(good_mean - poor_mean)
            
            analysis['good_form_pattern'] = good_mean
            analysis['poor_form_pattern'] = poor_mean
            analysis['pattern_difference'] = angle_diff
            
            # Identify most discriminative angles
            max_diff_indices = np.argmax(np.mean(angle_diff, axis=0))
            analysis['most_discriminative_angle'] = max_diff_indices
            
            # Range of motion analysis
            good_rom = np.max(good_form, axis=1) - np.min(good_form, axis=1)
            poor_rom = np.max(poor_form, axis=1) - np.min(poor_form, axis=1)
            
            analysis['good_form_rom'] = np.mean(good_rom, axis=0)
            analysis['poor_form_rom'] = np.mean(poor_rom, axis=0)
        
        return analysis

# Example usage and testing functions
def test_evaluator():
    """Test the evaluator with dummy data"""
    # Generate dummy data
    np.random.seed(42)
    n_samples = 1000
    
    y_true = np.random.randint(0, 3, n_samples)
    y_pred = np.random.randint(0, 3, n_samples)
    y_proba = np.random.rand(n_samples, 3)
    y_proba = y_proba / y_proba.sum(axis=1, keepdims=True)  # Normalize
    
    # Create evaluator
    evaluator = ModelEvaluator(['Good', 'Fair', 'Poor'])
    
    # Evaluate
    metrics = evaluator.evaluate_classification(y_true, y_pred, y_proba)
    
    # Generate plots
    evaluator.plot_confusion_matrix(y_true, y_pred, save_path='results/confusion_matrix.png')
    evaluator.plot_roc_curves(y_true, y_proba, save_path='results/roc_curves.png')
    
    # Generate report
    report = evaluator.generate_report(save_path='results/evaluation_report.md')
    
    print("Evaluation complete!")
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"F1-Score (Macro): {metrics['f1_macro']:.4f}")

if __name__ == "__main__":
    test_evaluator()