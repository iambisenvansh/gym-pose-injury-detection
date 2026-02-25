#!/usr/bin/env python3
"""
Simple Data Labeling Tool
Helps you label exercise videos for LSTM training
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path

# Add src to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src'))

class DataLabeler:
    """Interactive tool for labeling exercise data"""
    
    def __init__(self, angles_dir="data/processed/angles", labels_file="data/annotations/labels.csv"):
        self.angles_dir = Path(angles_dir)
        self.labels_file = Path(labels_file)
        self.labels_df = self.load_labels()
        
    def load_labels(self):
        """Load existing labels or create new DataFrame"""
        if self.labels_file.exists():
            try:
                df = pd.read_csv(self.labels_file, comment='#')
                print(f"✅ Loaded {len(df)} existing labels")
                return df
            except:
                print("⚠️  Could not load existing labels, creating new file")
        
        # Create new DataFrame with proper columns
        return pd.DataFrame(columns=[
            'sample_id', 'exercise', 'form_quality', 'injury_risk',
            'knee_valgus', 'forward_lean', 'depth_issue', 'asymmetry',
            'knee_angle_min', 'back_angle_max', 'notes', 'annotator', 'date'
        ])
    
    def get_unlabeled_files(self):
        """Find angle CSV files that haven't been labeled yet"""
        if not self.angles_dir.exists():
            print(f"❌ Angles directory not found: {self.angles_dir}")
            return []
        
        all_files = list(self.angles_dir.glob("*.csv"))
        labeled_ids = set(self.labels_df['sample_id'].values) if len(self.labels_df) > 0 else set()
        
        unlabeled = []
        for file in all_files:
            sample_id = file.stem  # filename without extension
            if sample_id not in labeled_ids:
                unlabeled.append(file)
        
        return unlabeled
    
    def analyze_angles(self, csv_file):
        """Analyze angle data and provide insights"""
        try:
            df = pd.read_csv(csv_file)
            
            analysis = {
                'total_frames': len(df),
                'duration_seconds': len(df) / 30,  # Assuming 30 FPS
            }
            
            # Analyze key angles if they exist
            if 'knee_angle' in df.columns:
                analysis['knee_angle_min'] = df['knee_angle'].min()
                analysis['knee_angle_max'] = df['knee_angle'].max()
                analysis['knee_angle_mean'] = df['knee_angle'].mean()
            
            if 'back_angle' in df.columns:
                analysis['back_angle_min'] = df['back_angle'].min()
                analysis['back_angle_max'] = df['back_angle'].max()
                analysis['back_angle_mean'] = df['back_angle'].mean()
            
            if 'hip_angle' in df.columns:
                analysis['hip_angle_min'] = df['hip_angle'].min()
                analysis['hip_angle_max'] = df['hip_angle'].max()
            
            # Check for asymmetry if left/right angles exist
            if 'left_knee_angle' in df.columns and 'right_knee_angle' in df.columns:
                diff = abs(df['left_knee_angle'] - df['right_knee_angle'])
                analysis['max_asymmetry'] = diff.max()
                analysis['mean_asymmetry'] = diff.mean()
            
            return analysis
            
        except Exception as e:
            print(f"❌ Error analyzing {csv_file}: {e}")
            return {}
    
    def display_analysis(self, analysis):
        """Display angle analysis in readable format"""
        print("\n" + "="*50)
        print("📊 ANGLE ANALYSIS")
        print("="*50)
        
        print(f"Total Frames: {analysis.get('total_frames', 'N/A')}")
        print(f"Duration: {analysis.get('duration_seconds', 0):.1f} seconds")
        
        if 'knee_angle_min' in analysis:
            print(f"\n🦵 Knee Angle:")
            print(f"  Min: {analysis['knee_angle_min']:.1f}° (deepest point)")
            print(f"  Max: {analysis['knee_angle_max']:.1f}° (standing)")
            print(f"  Mean: {analysis['knee_angle_mean']:.1f}°")
            
            # Provide guidance
            if analysis['knee_angle_min'] < 80:
                print("  ⚠️  Very deep squat (< 80°)")
            elif analysis['knee_angle_min'] > 120:
                print("  ⚠️  Shallow squat (> 120°) - Possible depth issue")
            else:
                print("  ✅ Good depth (80-120°)")
        
        if 'back_angle_max' in analysis:
            print(f"\n🏋️ Back Angle:")
            print(f"  Max: {analysis['back_angle_max']:.1f}° (maximum forward lean)")
            print(f"  Mean: {analysis['back_angle_mean']:.1f}°")
            
            # Provide guidance
            if analysis['back_angle_max'] > 45:
                print("  ⚠️  Excessive forward lean (> 45°)")
            elif analysis['back_angle_max'] < 30:
                print("  ✅ Good back position (< 30°)")
            else:
                print("  ⚠️  Moderate forward lean (30-45°)")
        
        if 'max_asymmetry' in analysis:
            print(f"\n⚖️  Asymmetry:")
            print(f"  Max difference: {analysis['max_asymmetry']:.1f}°")
            print(f"  Mean difference: {analysis['mean_asymmetry']:.1f}°")
            
            if analysis['max_asymmetry'] > 15:
                print("  ⚠️  Significant asymmetry (> 15°)")
            else:
                print("  ✅ Good symmetry (< 15°)")
        
        print("="*50)
    
    def get_user_input(self, prompt, options=None, default=None):
        """Get validated user input"""
        while True:
            if options:
                print(f"\n{prompt}")
                for i, option in enumerate(options, 1):
                    print(f"  {i}. {option}")
                if default:
                    user_input = input(f"Enter choice (default: {default}): ").strip()
                    if not user_input:
                        return default
                else:
                    user_input = input("Enter choice: ").strip()
                
                try:
                    choice_idx = int(user_input) - 1
                    if 0 <= choice_idx < len(options):
                        return options[choice_idx]
                    else:
                        print("❌ Invalid choice, try again")
                except ValueError:
                    print("❌ Please enter a number")
            else:
                user_input = input(f"{prompt}: ").strip()
                if user_input or default:
                    return user_input if user_input else default
    
    def label_sample(self, csv_file):
        """Interactive labeling for one sample"""
        sample_id = csv_file.stem
        
        print("\n" + "🏷️ "*25)
        print(f"LABELING: {sample_id}")
        print("🏷️ "*25)
        
        # Analyze angles
        analysis = self.analyze_angles(csv_file)
        self.display_analysis(analysis)
        
        # Get labels from user
        print("\n📝 LABELING QUESTIONS:")
        
        exercise = self.get_user_input(
            "Exercise type",
            options=['squat', 'deadlift', 'bench_press', 'other'],
            default='squat'
        )
        
        form_quality = self.get_user_input(
            "Form quality",
            options=['correct', 'incorrect']
        )
        
        injury_risk = self.get_user_input(
            "Injury risk level",
            options=['low', 'medium', 'high']
        )
        
        print("\n🔍 SPECIFIC ISSUES (answer yes/no):")
        
        knee_valgus = self.get_user_input(
            "Knee valgus (knees cave inward)?",
            options=['yes', 'no'],
            default='no'
        )
        
        forward_lean = self.get_user_input(
            "Excessive forward lean?",
            options=['yes', 'no'],
            default='no'
        )
        
        depth_issue = self.get_user_input(
            "Insufficient depth?",
            options=['yes', 'no'],
            default='no'
        )
        
        asymmetry = self.get_user_input(
            "Left/right asymmetry?",
            options=['yes', 'no'],
            default='no'
        )
        
        notes = input("\n📌 Additional notes (optional): ").strip()
        annotator = input("Your name/ID (optional): ").strip() or "annotator_1"
        
        # Create label entry
        label_entry = {
            'sample_id': sample_id,
            'exercise': exercise,
            'form_quality': form_quality,
            'injury_risk': injury_risk,
            'knee_valgus': knee_valgus,
            'forward_lean': forward_lean,
            'depth_issue': depth_issue,
            'asymmetry': asymmetry,
            'knee_angle_min': analysis.get('knee_angle_min', ''),
            'back_angle_max': analysis.get('back_angle_max', ''),
            'notes': notes,
            'annotator': annotator,
            'date': datetime.now().strftime('%Y-%m-%d')
        }
        
        return label_entry
    
    def save_labels(self):
        """Save labels to CSV file"""
        try:
            # Create directory if it doesn't exist
            self.labels_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Save with header comments
            with open(self.labels_file, 'w') as f:
                f.write("# Exercise Form Quality Labels\n")
                f.write("# Generated by label_data.py\n")
                f.write(f"# Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("#\n")
                
            # Append DataFrame
            self.labels_df.to_csv(self.labels_file, mode='a', index=False)
            print(f"\n✅ Labels saved to {self.labels_file}")
            
        except Exception as e:
            print(f"❌ Error saving labels: {e}")
    
    def run_interactive_labeling(self):
        """Run interactive labeling session"""
        print("🏷️  INTERACTIVE DATA LABELING TOOL")
        print("="*50)
        
        # Get unlabeled files
        unlabeled_files = self.get_unlabeled_files()
        
        if not unlabeled_files:
            print("✅ All files are already labeled!")
            print(f"Total labeled samples: {len(self.labels_df)}")
            return
        
        print(f"\n📊 Status:")
        print(f"  Labeled: {len(self.labels_df)}")
        print(f"  Unlabeled: {len(unlabeled_files)}")
        print(f"  Total: {len(self.labels_df) + len(unlabeled_files)}")
        
        print(f"\n📁 Unlabeled files:")
        for i, file in enumerate(unlabeled_files[:10], 1):
            print(f"  {i}. {file.name}")
        if len(unlabeled_files) > 10:
            print(f"  ... and {len(unlabeled_files) - 10} more")
        
        # Ask if user wants to continue
        response = input("\n🚀 Start labeling? (y/n): ").strip().lower()
        if response not in ['y', 'yes']:
            print("Labeling cancelled")
            return
        
        # Label each file
        for i, csv_file in enumerate(unlabeled_files, 1):
            print(f"\n\n{'='*60}")
            print(f"Progress: {i}/{len(unlabeled_files)}")
            print(f"{'='*60}")
            
            try:
                label_entry = self.label_sample(csv_file)
                
                # Add to DataFrame
                self.labels_df = pd.concat([
                    self.labels_df,
                    pd.DataFrame([label_entry])
                ], ignore_index=True)
                
                print(f"\n✅ Labeled: {csv_file.name}")
                
                # Save after each label (in case of interruption)
                self.save_labels()
                
                # Ask if user wants to continue
                if i < len(unlabeled_files):
                    response = input("\n➡️  Continue to next file? (y/n/q to quit): ").strip().lower()
                    if response in ['n', 'no', 'q', 'quit']:
                        print(f"\n⏸️  Labeling paused. Progress saved.")
                        print(f"Labeled {i} out of {len(unlabeled_files)} files")
                        break
                
            except KeyboardInterrupt:
                print("\n\n⏸️  Labeling interrupted. Progress saved.")
                break
            except Exception as e:
                print(f"\n❌ Error labeling {csv_file.name}: {e}")
                response = input("Continue to next file? (y/n): ").strip().lower()
                if response not in ['y', 'yes']:
                    break
        
        print("\n" + "="*60)
        print("🎉 LABELING SESSION COMPLETE")
        print("="*60)
        print(f"Total labeled samples: {len(self.labels_df)}")
        print(f"Labels saved to: {self.labels_file}")
        
        # Show summary
        if len(self.labels_df) > 0:
            print("\n📊 Summary:")
            print(f"  Correct form: {(self.labels_df['form_quality'] == 'correct').sum()}")
            print(f"  Incorrect form: {(self.labels_df['form_quality'] == 'incorrect').sum()}")
            print(f"  Low risk: {(self.labels_df['injury_risk'] == 'low').sum()}")
            print(f"  Medium risk: {(self.labels_df['injury_risk'] == 'medium').sum()}")
            print(f"  High risk: {(self.labels_df['injury_risk'] == 'high').sum()}")

def main():
    """Main function"""
    print("🏋️ WEIGHTLIFTING FORM LABELING TOOL")
    print("="*60)
    print("This tool helps you label your exercise data for LSTM training")
    print("="*60)
    
    # Initialize labeler
    labeler = DataLabeler()
    
    # Run interactive labeling
    labeler.run_interactive_labeling()

if __name__ == "__main__":
    main()