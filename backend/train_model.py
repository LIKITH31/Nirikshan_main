#!/usr/bin/env python3
"""
Quick training script for Nirikshan Severity Analysis
Optimized for fast training (under 1 hour) with real datasets
"""

import sys
import os
import logging
import pandas as pd
import numpy as np
from pathlib import Path

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def create_sample_dataset(n_samples=1000):
    """Create a sample dataset for testing if no real data is available"""
    print(f"📝 Creating sample dataset with {n_samples} samples...")
    
    np.random.seed(42)
    
    # Generate realistic accident features
    samples_per_class = n_samples // 3
    
    # Minor accidents (low deformation, low speed)
    minor_deformation = np.random.exponential(8, samples_per_class)
    minor_speed = np.random.gamma(1.5, 8, samples_per_class)
    minor_labels = np.zeros(samples_per_class)
    
    # Major accidents (medium deformation, medium speed)
    major_deformation = np.random.exponential(20, samples_per_class)
    major_speed = np.random.gamma(2, 20, samples_per_class)
    major_labels = np.ones(samples_per_class)
    
    # Critical accidents (high deformation, high speed)
    critical_deformation = np.random.exponential(40, samples_per_class)
    critical_speed = np.random.gamma(2.5, 30, samples_per_class)
    critical_labels = np.full(samples_per_class, 2)
    
    # Combine all data
    deformation = np.concatenate([minor_deformation, major_deformation, critical_deformation])
    speed = np.concatenate([minor_speed, major_speed, critical_speed])
    labels = np.concatenate([minor_labels, major_labels, critical_labels])
    
    # Clip values to reasonable ranges
    deformation = np.clip(deformation, 0, 100)
    speed = np.clip(speed, 0, 100)
    
    # Create DataFrame
    df = pd.DataFrame({
        'deformation_score': deformation,
        'speed_estimate': speed,
        'severity_label': labels.astype(int)
    })
    
    # Shuffle the data
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Save to model directory
    model_dir = Path('model')
    model_dir.mkdir(exist_ok=True)
    
    dataset_path = model_dir / 'sample_dataset.csv'
    df.to_csv(dataset_path, index=False)
    
    print(f"✅ Sample dataset created: {dataset_path}")
    print(f"📊 Label distribution:")
    print(f"   MINOR (0): {sum(labels == 0)} samples")
    print(f"   MAJOR (1): {sum(labels == 1)} samples")
    print(f"   CRITICAL (2): {sum(labels == 2)} samples")
    
    return str(dataset_path)

def validate_dataset(csv_path):
    """Validate dataset format and quality"""
    try:
        df = pd.read_csv(csv_path)
        
        print(f"📊 Dataset validation for: {csv_path}")
        print(f"   Shape: {df.shape}")
        print(f"   Columns: {df.columns.tolist()}")
        
        # Check required columns
        required_cols = ['deformation_score', 'speed_estimate', 'severity_label']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            print(f"❌ Missing columns: {missing_cols}")
            return False
        
        # Check data types and ranges
        print(f"   Deformation range: {df['deformation_score'].min():.2f} - {df['deformation_score'].max():.2f}")
        print(f"   Speed range: {df['speed_estimate'].min():.2f} - {df['speed_estimate'].max():.2f}")
        
        # Check labels
        unique_labels = sorted(df['severity_label'].unique())
        print(f"   Severity labels: {unique_labels}")
        
        if not set(unique_labels).issubset({0, 1, 2}):
            print(f"❌ Invalid severity labels. Must be 0, 1, or 2")
            return False
        
        # Check for missing values
        missing_values = df.isnull().sum()
        if missing_values.any():
            print(f"⚠️ Missing values found:")
            for col, count in missing_values.items():
                if count > 0:
                    print(f"     {col}: {count} missing")
        
        # Label distribution
        label_counts = df['severity_label'].value_counts().sort_index()
        print(f"   Label distribution:")
        for label, count in label_counts.items():
            severity_name = ['MINOR', 'MAJOR', 'CRITICAL'][label]
            print(f"     {severity_name} ({label}): {count} samples ({count/len(df)*100:.1f}%)")
        
        print("✅ Dataset validation passed")
        return True
        
    except Exception as e:
        print(f"❌ Dataset validation failed: {str(e)}")
        return False

def train_model(dataset_path):
    """Train the severity analysis model"""
    try:
        print(f"\n🚀 Starting model training...")
        print(f"📁 Dataset: {dataset_path}")
        
        # Import training function
        from severity import train_with_dataset
        
        # Train the model
        accuracy, training_time = train_with_dataset(dataset_path)
        
        print(f"\n✅ Training completed successfully!")
        print(f"📊 Results:")
        print(f"   Accuracy: {accuracy:.3f} ({accuracy*100:.1f}%)")
        print(f"   Training time: {training_time:.2f} seconds")
        
        if training_time < 60:
            print(f"⚡ Fast training completed in under 1 minute!")
        elif training_time < 3600:
            print(f"🕐 Training completed in {training_time/60:.1f} minutes")
        else:
            print(f"🕐 Training took {training_time/3600:.1f} hours")
        
        return accuracy, training_time
        
    except Exception as e:
        print(f"❌ Training failed: {str(e)}")
        return 0.0, 0.0

def test_trained_model():
    """Test the trained model with sample predictions"""
    try:
        print(f"\n🧪 Testing trained model...")
        
        from severity import predict_severity
        
        test_cases = [
            ([5.0, 10.0], "Minor fender bender"),
            ([15.0, 25.0], "Low-speed collision"),
            ([35.0, 45.0], "Moderate accident"),
            ([50.0, 65.0], "Serious collision"),
            ([75.0, 85.0], "High-speed crash"),
            ([90.0, 95.0], "Severe accident")
        ]
        
        print(f"   Test predictions:")
        for features, description in test_cases:
            severity, injury = predict_severity(features)
            deformation, speed = features
            print(f"     {description:20} (D:{deformation:4.1f}, S:{speed:4.1f}) → {severity:8} | {injury}")
        
        print("✅ Model testing completed")
        
    except Exception as e:
        print(f"❌ Model testing failed: {str(e)}")

def main():
    """Main training workflow"""
    print("🚀 Nirikshan Severity Analysis - Quick Training")
    print("=" * 60)
    
    # Check for existing datasets
    possible_datasets = [
        'model/accident_dataset.csv',
        'model/your_dataset.csv', 
        'model/training_data.csv',
        'accident_data.csv',
        'dataset.csv'
    ]
    
    dataset_found = None
    for dataset_path in possible_datasets:
        if os.path.exists(dataset_path):
            dataset_found = dataset_path
            print(f"📁 Found existing dataset: {dataset_path}")
            break
    
    if dataset_found:
        # Validate existing dataset
        if validate_dataset(dataset_found):
            # Train with existing dataset
            accuracy, training_time = train_model(dataset_found)
        else:
            print("❌ Dataset validation failed. Creating sample dataset instead.")
            dataset_found = create_sample_dataset()
            accuracy, training_time = train_model(dataset_found)
    else:
        # No dataset found, create sample
        print("📝 No dataset found. Creating sample dataset for demonstration...")
        response = input("Create sample dataset? (y/n): ").lower().strip()
        
        if response in ['y', 'yes', '']:
            dataset_found = create_sample_dataset()
            accuracy, training_time = train_model(dataset_found)
        else:
            print("ℹ️ Training cancelled. Please provide a dataset and run again.")
            print("\nTo use your own dataset:")
            print("1. Create a CSV file with columns: deformation_score, speed_estimate, severity_label")
            print("2. Place it in the backend directory")
            print("3. Run this script again")
            return
    
    # Test the trained model
    if accuracy > 0:
        test_trained_model()
        
        print(f"\n🎉 Training Summary:")
        print(f"   Dataset: {dataset_found}")
        print(f"   Accuracy: {accuracy:.3f} ({accuracy*100:.1f}%)")
        print(f"   Time: {training_time:.2f} seconds")
        print(f"\n✅ Your severity analysis model is now ready!")
        print(f"   The model will automatically be used by the Nirikshan system.")
        print(f"   No changes needed to the main application code.")
    else:
        print(f"\n❌ Training failed. Please check the error messages above.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n⏹️ Training interrupted by user")
    except Exception as e:
        print(f"\n💥 Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
