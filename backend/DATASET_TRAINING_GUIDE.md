# Quick Dataset Training Guide for Nirikshan Severity Analysis

## 🚀 Quick Setup (Under 1 Hour Training)

This guide helps you train the accident severity analysis with your real datasets quickly and efficiently.

## 📊 Dataset Format Options

### Option 1: CSV Dataset (Recommended for Speed)

Create a CSV file with pre-extracted features:

```csv
deformation_score,speed_estimate,severity_label
15.2,25.4,0
45.8,67.3,1
78.9,89.1,2
12.1,18.7,0
```

**Columns:**
- `deformation_score`: Vehicle damage level (0-100)
- `speed_estimate`: Motion intensity (0-100) 
- `severity_label`: 0=MINOR, 1=MAJOR, 2=CRITICAL

### Option 2: Video Dataset

If you have accident videos:

**Folder Structure:**
```
accident_videos/
├── accident1.mp4
├── accident2.mp4
├── accident3.mp4
└── labels.csv
```

**labels.csv:**
```csv
video_name,severity_label
accident1.mp4,0
accident2.mp4,1
accident3.mp4,2
```

## 🔧 Training Methods

### Method 1: Train with CSV (Fastest)

```python
from app.severity import train_with_dataset

# Train with your CSV dataset
accuracy, training_time = train_with_dataset('path/to/your/dataset.csv')
print(f"Training completed! Accuracy: {accuracy:.3f}, Time: {training_time:.2f}s")
```

### Method 2: Train with Videos

```python
from app.severity import train_with_videos

# Train with video files
accuracy, training_time = train_with_videos(
    video_folder='path/to/accident_videos',
    labels_file='path/to/labels.csv'
)
print(f"Training completed! Accuracy: {accuracy:.3f}, Time: {training_time:.2f}s")
```

## 📝 Step-by-Step Training Process

### Step 1: Prepare Your Dataset

Choose one of these approaches based on your data:

#### If you have accident videos:
1. Create a folder with your accident videos
2. Create a `labels.csv` file mapping video names to severity levels
3. Use Method 2 above

#### If you have feature data:
1. Create a CSV with deformation_score, speed_estimate, severity_label columns
2. Use Method 1 above

### Step 2: Run Training Script

Create this training script (`train_model.py`):

```python
#!/usr/bin/env python3
import sys
import os
import logging

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    print("🚀 Starting Nirikshan Severity Analysis Training")
    print("=" * 60)
    
    # Option 1: Train with CSV dataset
    dataset_csv = "model/your_dataset.csv"  # Update this path
    if os.path.exists(dataset_csv):
        print(f"📊 Training with CSV dataset: {dataset_csv}")
        from severity import train_with_dataset
        accuracy, time_taken = train_with_dataset(dataset_csv)
        print(f"✅ CSV Training Results: Accuracy={accuracy:.3f}, Time={time_taken:.2f}s")
    
    # Option 2: Train with videos (uncomment if you have videos)
    # video_folder = "accident_videos"
    # labels_file = "video_labels.csv"
    # if os.path.exists(video_folder) and os.path.exists(labels_file):
    #     print(f"🎬 Training with videos from: {video_folder}")
    #     from severity import train_with_videos
    #     accuracy, time_taken = train_with_videos(video_folder, labels_file)
    #     print(f"✅ Video Training Results: Accuracy={accuracy:.3f}, Time={time_taken:.2f}s")
    
    # Test the trained model
    print("\n🧪 Testing trained model...")
    from severity import predict_severity
    
    test_cases = [
        ([10.0, 15.0], "Minor accident test"),
        ([40.0, 55.0], "Major accident test"),
        ([75.0, 85.0], "Critical accident test")
    ]
    
    for features, description in test_cases:
        severity, injury = predict_severity(features)
        print(f"  {description}: {severity} | {injury}")
    
    print("\n🎉 Training completed successfully!")
    print("Your model is now ready to use with the Nirikshan system.")

if __name__ == "__main__":
    main()
```

### Step 3: Run Training

```bash
cd backend
python train_model.py
```

## 📈 Performance Optimization

### For Quick Training (< 1 hour):
- **Dataset size**: 500-5000 samples optimal
- **Model settings**: 50 trees, max depth 8 (already optimized)
- **Features**: Only 2 features (deformation + speed) for speed
- **CPU usage**: Uses all available cores

### Expected Training Times:
- **500 samples**: ~30 seconds
- **1000 samples**: ~1-2 minutes  
- **5000 samples**: ~5-15 minutes
- **10000+ samples**: ~30-60 minutes

## 🔍 Dataset Quality Tips

### Good Dataset Characteristics:
1. **Balanced classes**: Similar numbers of MINOR/MAJOR/CRITICAL samples
2. **Diverse scenarios**: Different accident types, speeds, damage levels
3. **Quality labels**: Accurate severity classifications
4. **Sufficient size**: At least 300+ samples (100 per class)

### Sample Data Generation:
If you need to create sample data quickly:

```python
import pandas as pd
import numpy as np

# Generate sample dataset
np.random.seed(42)
n_samples = 1000

# Generate realistic features
deformation = np.concatenate([
    np.random.exponential(10, n_samples//3),      # Minor accidents
    np.random.exponential(25, n_samples//3),      # Major accidents  
    np.random.exponential(45, n_samples//3)       # Critical accidents
])

speed = np.concatenate([
    np.random.gamma(2, 10, n_samples//3),         # Minor accidents
    np.random.gamma(2, 25, n_samples//3),         # Major accidents
    np.random.gamma(2, 40, n_samples//3)          # Critical accidents
])

labels = np.concatenate([
    np.zeros(n_samples//3),                       # Minor: 0
    np.ones(n_samples//3),                        # Major: 1  
    np.full(n_samples//3, 2)                      # Critical: 2
])

# Create DataFrame
df = pd.DataFrame({
    'deformation_score': deformation,
    'speed_estimate': speed,
    'severity_label': labels.astype(int)
})

# Save dataset
df.to_csv('backend/model/sample_dataset.csv', index=False)
print(f"Sample dataset created with {len(df)} samples")
```

## 🚨 Troubleshooting

### Common Issues:

1. **"Dataset file not found"**
   - Check file path is correct
   - Ensure CSV file exists in specified location

2. **"Missing required columns"**
   - Verify CSV has: deformation_score, speed_estimate, severity_label
   - Check column names match exactly (case sensitive)

3. **"Invalid severity labels"**
   - Labels must be 0, 1, or 2 only
   - No missing values in severity_label column

4. **Training too slow**
   - Reduce dataset size to 1000-5000 samples
   - Use CSV format instead of videos
   - Ensure sufficient RAM available

### Quick Fixes:

```python
# Check your dataset
import pandas as pd
df = pd.read_csv('your_dataset.csv')
print("Dataset shape:", df.shape)
print("Columns:", df.columns.tolist())
print("Label distribution:", df['severity_label'].value_counts())
print("Missing values:", df.isnull().sum())
```

## 🎯 Integration with Nirikshan

Once trained, your model automatically integrates with the main Nirikshan system:

1. **No code changes needed** in main app.py
2. **Backward compatible** with existing severity prediction calls
3. **Automatic model loading** when system starts
4. **Improved predictions** based on your real data

The system will use your trained model instead of synthetic data, providing much better accuracy for your specific use case.

## 📊 Model Performance Tracking

Training logs are saved to `backend/model/training_log.json`:

```json
{
  "timestamp": "2025-11-16T10:30:00",
  "training_samples": 800,
  "test_samples": 200,
  "accuracy": 0.892,
  "training_time_seconds": 45.2,
  "model_params": {
    "n_estimators": 50,
    "max_depth": 8
  }
}
```

This helps you track model performance over time and compare different training runs.
