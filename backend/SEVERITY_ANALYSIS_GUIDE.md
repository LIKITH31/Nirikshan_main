# Enhanced Accident Severity Analysis System

## Overview

The enhanced accident severity analysis system provides comprehensive accident assessment using multiple feature extraction techniques and machine learning models. This system analyzes video frames to predict both accident severity and potential injuries with confidence scores.

## Key Features

### 1. Enhanced Feature Extraction

#### Video Analysis (`video_utils.py`)
- **Deformation Analysis**: Multi-technique approach using pixel differences, edge detection, structural similarity, and contour analysis
- **Speed Estimation**: Enhanced optical flow analysis with multi-frame processing and noise filtering
- **Motion Pattern Analysis**: Detects sudden stops, direction changes, and motion consistency

#### Pose Analysis (`pose_utils.py`)
- **MediaPipe Integration**: Advanced human pose detection and analysis
- **Abnormal Pose Detection**: Identifies unnatural body positions that may indicate injury
- **Fall Detection**: Recognizes when people have fallen or are in distress
- **Body Orientation**: Analyzes body angle and positioning
- **Limb Angle Analysis**: Detects extreme joint angles that may indicate injury
- **Fallback Analysis**: Computer vision-based analysis when MediaPipe is unavailable

### 2. Machine Learning Models (`severity.py`)

#### Severity Prediction
- **Random Forest Classifier**: Trained on comprehensive feature sets
- **Confidence Scoring**: Provides prediction confidence for each classification
- **Feature Importance**: Shows which features contributed most to the prediction
- **Fallback Heuristics**: Rule-based predictions when models are unavailable

#### Injury Prediction
- **Separate Model**: Dedicated model for injury severity assessment
- **Multi-class Classification**: None, Minor, Major injury categories
- **Pose-based Features**: Leverages human pose analysis for injury prediction

## Feature Set

The system uses 10 comprehensive features for prediction:

1. **Deformation Score** (0-100): Vehicle/object damage assessment
2. **Speed Estimate** (0-100): Motion magnitude analysis
3. **Motion Consistency** (0-100): Smoothness of motion patterns
4. **Direction Changes** (0-100): Frequency of direction changes
5. **Sudden Stops** (0-100): Detection of abrupt motion cessation
6. **Abnormal Pose** (0-100): Human pose abnormality score
7. **Fall Detection** (0-100): Likelihood of person falling/fallen
8. **Body Orientation** (0-90): Angle from vertical position
9. **Limb Angles** (0-100): Extreme joint angle detection
10. **Pose Confidence** (0-100): Reliability of pose detection

## Severity Classifications

### Accident Severity
- **MINOR**: Low impact accidents with minimal damage
- **MAJOR**: Moderate impact with potential injuries
- **CRITICAL**: High impact with likely severe injuries

### Injury Prediction
- **None**: No injuries expected
- **Minor Injury**: Light injuries possible
- **Major Injury**: Serious injuries likely

## API Integration

### Basic Usage
```python
from app.severity import predict_severity

# Basic prediction (backward compatible)
features = [deformation, speed, pose_features]
severity, injury = predict_severity(features)
```

### Enhanced Usage
```python
from app.severity import predict_severity_detailed

# Detailed prediction with confidence and feature importance
features = [deformation, speed, motion_features, pose_features]
severity, injury, sev_conf, inj_conf, importance = predict_severity_detailed(features)
```

### Feature Extraction
```python
from app.video_utils import compute_deformation, estimate_speed, analyze_motion_patterns
from app.pose_utils import analyze_pose

# Extract features from video frames
deformation = compute_deformation(frame1, frame2)
speed = estimate_speed(frame_sequence)
motion_patterns = analyze_motion_patterns(frame_sequence)
pose_features = analyze_pose(frame)

# Combine for prediction
features = [deformation, speed, motion_patterns, pose_features]
```

## WebSocket Response Format

The enhanced system provides detailed accident information via WebSocket:

```json
{
  "type": "accident",
  "accident_detected": true,
  "frame_number": 1234,
  "confidence": 0.95,
  "accident_type": "car_accident",
  "location": "Highway Mile 45",
  "severity": "MAJOR",
  "injury_prediction": "minor injury",
  "severity_confidence": 0.87,
  "injury_confidence": 0.73,
  "analysis_features": {
    "deformation_score": 45.2,
    "speed_estimate": 67.8,
    "motion_patterns": [23.4, 12.1, 8.9],
    "pose_analysis": [15.6, 8.2, 45.0, 12.3, 78.9]
  },
  "feature_importance": {
    "deformation_score": {
      "value": 45.2,
      "importance": 0.25,
      "contribution": 11.3
    }
  },
  "message": "car_accident detected at frame 1234 - Severity: MAJOR (0.87 confidence)",
  "timestamp": 1699123456.789
}
```

## Installation and Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Model Initialization
The system automatically creates and trains default models on first run. Models are saved to:
- `backend/model/rf_severity.pkl` - Severity prediction model
- `backend/model/rf_injury.pkl` - Injury prediction model  
- `backend/model/feature_scaler.pkl` - Feature normalization scaler

### 3. MediaPipe Setup (Optional)
For enhanced pose analysis, ensure MediaPipe is properly installed:
```bash
pip install mediapipe>=0.9.0
```

If MediaPipe is unavailable, the system automatically falls back to computer vision-based pose analysis.

## Performance Optimization

### Model Training
- Models are trained with synthetic data initially
- Replace with real accident data for better performance
- Retrain models periodically with new data

### Feature Extraction
- Frame buffering optimizes multi-frame analysis
- Configurable analysis parameters for different scenarios
- Efficient OpenCV operations for real-time processing

### Memory Management
- Singleton pattern for model instances
- Lazy loading of heavy dependencies
- Efficient frame buffer management

## Troubleshooting

### Common Issues

1. **MediaPipe Import Error**
   - System automatically falls back to basic pose analysis
   - Install MediaPipe for enhanced features

2. **Model Loading Errors**
   - System creates default models automatically
   - Check file permissions in model directory

3. **Feature Extraction Errors**
   - Robust error handling with fallback values
   - Logs provide detailed error information

### Logging
Enable detailed logging for debugging:
```python
import logging
logging.basicConfig(level=logging.INFO)
```

## Future Enhancements

### Planned Features
- Real accident dataset integration
- Advanced ensemble methods
- Environmental factor analysis
- Vehicle type classification
- Weather condition integration
- Time-of-day analysis

### Model Improvements
- Deep learning integration
- Transfer learning from pre-trained models
- Online learning capabilities
- Multi-modal fusion (audio + video)

## Contributing

When adding new features:
1. Maintain backward compatibility
2. Add comprehensive error handling
3. Include fallback mechanisms
4. Update feature documentation
5. Add unit tests for new functionality

## License

This enhanced severity analysis system is part of the Nirikshan project and follows the same MIT license terms.
