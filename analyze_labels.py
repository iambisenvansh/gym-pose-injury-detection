#!/usr/bin/env python3
"""
Analyze Labels: Check labeling progress and statistics
"""

import pandas as pd
import os
from pathlib import Path

def analyze_labels(labels_file="data/annotations/labels.csv"):
    """Analyze labeling progress and statistics"""
    
    print("📊 LABEL ANALYSIS")
    print("="*60)
    
    # Check if labels file exists
    if not os.path.exists(labels_file):
        print(f"❌ Labels file not found: {labels_file}")
        print(f"\n💡 Start labeling with: python tools/label_data.py")
        return
    
    # Load labels
    try:
        df = pd.read_csv(labels_file, comment='#')
        
        if len(df) == 0:
            print("⚠️  Labels file is empty")
            print(f"\n💡 Start labeling with: python tools/label_data.py")
            return
        
    except Exception as e:
        print(f"❌ Error loading labels: {e}")
        return
    
    # Basic statistics
    print(f"\n📈 OVERALL STATISTICS")
    print(f"{'='*60}")
    print(f"Total labeled samples: {len(df)}")
    
    # Exercise types
    if 'exercise' in df.columns:
        print(f"\n🏋️ By Exercise Type:")
        exercise_counts = df['exercise'].value_counts()
        for exercise, count in exercise_counts.items():
            print(f"  {exercise}: {count}")
    
    # Form quality
    if 'form_quality' in df.columns:
        print(f"\n✅ By Form Quality:")
        form_counts = df['form_quality'].value_counts()
        for form, count in form_counts.items():
            percentage = (count / len(df)) * 100
            print(f"  {form}: {count} ({percentage:.1f}%)")
        
        # Check balance
        if len(form_counts) == 2:
            ratio = form_counts.max() / form_counts.min()
            if ratio > 2:
                print(f"  ⚠️  Imbalanced dataset (ratio: {ratio:.1f}:1)")
                print(f"  💡 Try to balance correct/incorrect examples")
            else:
                print(f"  ✅ Well-balanced dataset")
    
    # Injury risk
    if 'injury_risk' in df.columns:
        print(f"\n⚠️  By Injury Risk:")
        risk_counts = df['injury_risk'].value_counts()
        for risk, count in risk_counts.items():
            print(f"  {risk}: {count}")
    
    # Specific issues
    print(f"\n🔍 Specific Issues:")
    issue_columns = ['knee_valgus', 'forward_lean', 'depth_issue', 'asymmetry']
    for col in issue_columns:
        if col in df.columns:
            yes_count = (df[col] == 'yes').sum()
            if yes_count > 0:
                print(f"  {col.replace('_', ' ').title()}: {yes_count}")
    
    # Annotators
    if 'annotator' in df.columns:
        print(f"\n👤 By Annotator:")
        annotator_counts = df['annotator'].value_counts()
        for annotator, count in annotator_counts.items():
            print(f"  {annotator}: {count}")
    
    # Recent labels
    if 'date' in df.columns:
        print(f"\n📅 Recent Labels:")
        recent = df.nlargest(5, 'date')[['sample_id', 'form_quality', 'date']]
        for _, row in recent.iterrows():
            print(f"  {row['sample_id']}: {row['form_quality']} ({row['date']})")
    
    # Recommendations
    print(f"\n{'='*60}")
    print(f"💡 RECOMMENDATIONS")
    print(f"{'='*60}")
    
    if len(df) < 50:
        print(f"⚠️  You have {len(df)} labeled samples")
        print(f"   Recommended: At least 50-100 for training")
        print(f"   Continue labeling: python tools/label_data.py")
    elif len(df) < 100:
        print(f"✅ You have {len(df)} labeled samples")
        print(f"   This is good! For better results, aim for 100+")
    else:
        print(f"🎉 Excellent! You have {len(df)} labeled samples")
        print(f"   You're ready for LSTM training!")
    
    # Check for unlabeled files
    angles_dir = Path("data/processed/angles")
    if angles_dir.exists():
        angle_files = list(angles_dir.glob("*.csv"))
        labeled_ids = set(df['sample_id'].values)
        unlabeled = [f for f in angle_files if f.stem not in labeled_ids]
        
        if unlabeled:
            print(f"\n📋 Unlabeled files remaining: {len(unlabeled)}")
            print(f"   Continue labeling: python tools/label_data.py")
        else:
            print(f"\n✅ All angle files are labeled!")
    
    # Next steps
    print(f"\n{'='*60}")
    print(f"🚀 NEXT STEPS")
    print(f"{'='*60}")
    
    if len(df) >= 50:
        print(f"1. ✅ You have enough labels for training")
        print(f"2. 📊 Split data: python prepare_lstm_data.py")
        print(f"3. 🧠 Train LSTM: python src/training/train.py")
    else:
        print(f"1. 📝 Continue labeling: python tools/label_data.py")
        print(f"2. 🎯 Target: {50 - len(df)} more labels needed")

def main():
    """Main function"""
    analyze_labels()

if __name__ == "__main__":
    main()