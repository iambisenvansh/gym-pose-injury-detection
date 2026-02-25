# Data Directory Structure

## Overview
This directory contains all data used in the weightlifting form detection project.

## Structure

### raw/
- **squat/**: Raw video files of squat exercises
- **deadlift/**: Raw video files of deadlift exercises
- Store original videos in MP4 format
- Naming convention: `{exercise}_{participant_id}_{trial_number}.mp4`

### processed/
- **keypoints/**: Extracted pose keypoints from MediaPipe
  - Format: JSON or CSV files with 33 body landmarks per frame
- **angles/**: Calculated joint angles (knee, hip, ankle, etc.)
  - Format: CSV files with angle measurements over time

### annotations/
- **labels.csv**: Ground truth labels for form quality and injury risk
- Manual annotations by fitness experts
- Used for supervised learning

## Data Collection Guidelines
1. Record videos at 30 FPS minimum
2. Ensure good lighting and clear view of participant
3. Include both correct and incorrect form examples
4. Get proper consent from participants
5. Anonymize data for privacy