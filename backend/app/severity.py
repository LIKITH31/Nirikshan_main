import pickle
import os
import numpy as np
import logging
import json
from datetime import datetime

# Optional imports - only needed for training
try:
    import pandas as pd
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, classification_report
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logging.warning("sklearn/pandas not available. Training disabled, but prediction will work with fallback.")

# Model paths
MODEL_DIR = os.path.join(os.path.dirname(__file__), '..', 'model')
SEVERITY_MODEL_PATH = os.path.join(MODEL_DIR, 'rf_severity.pkl')
SCALER_PATH = os.path.join(MODEL_DIR, 'feature_scaler.pkl')
DATASET_PATH = os.path.join(MODEL_DIR, 'accident_dataset.csv')
TRAINING_LOG_PATH = os.path.join(MODEL_DIR, 'training_log.json')

class QuickSeverityAnalyzer:
    """Lightweight severity analysis optimized for quick training with real datasets"""
    
    def __init__(self):
        self.severity_model = None
        self.scaler = None
        self.feature_names = ['deformation_score', 'speed_estimate']
        self.training_history = []
        os.makedirs(MODEL_DIR, exist_ok=True)
        self._load_models()
    
    def _load_models(self):
        """Load trained models and scaler"""
        try:
            if os.path.exists(SEVERITY_MODEL_PATH):
                with open(SEVERITY_MODEL_PATH, 'rb') as f:
                    self.severity_model = pickle.load(f)
                logging.info("✅ Severity model loaded successfully")
            
            if os.path.exists(SCALER_PATH):
                with open(SCALER_PATH, 'rb') as f:
                    self.scaler = pickle.load(f)
                logging.info("✅ Feature scaler loaded successfully")
            
            if os.path.exists(TRAINING_LOG_PATH):
                with open(TRAINING_LOG_PATH, 'r') as f:
                    self.training_history = json.load(f)
            
            if self.severity_model is None:
                self._create_basic_scaler()
                
        except Exception as e:
            logging.error(f"Error loading models: {str(e)}")
            self._create_basic_scaler()
    
    def _create_basic_scaler(self):
        """Create basic scaler for feature normalization"""
        if SKLEARN_AVAILABLE:
            self.scaler = StandardScaler()
            dummy_data = np.array([[10.0, 20.0], [50.0, 60.0], [90.0, 100.0]])
            self.scaler.fit(dummy_data)
            logging.info("✅ Basic scaler created")
        else:
            self.scaler = None
            logging.info("✅ No scaler created (sklearn not available)")
    
    def prepare_dataset_from_csv(self, csv_path):
        """
        Prepare dataset from CSV file for training.
        Expected CSV format:
        deformation_score,speed_estimate,severity_label
        25.5,45.2,1
        10.1,15.3,0
        ...
        
        Severity labels: 0=MINOR, 1=MAJOR, 2=CRITICAL
        """
        try:
            if not SKLEARN_AVAILABLE:
                raise ImportError("pandas/sklearn required for training. Install with: pip install scikit-learn pandas")
            
            if not os.path.exists(csv_path):
                raise FileNotFoundError(f"Dataset file not found: {csv_path}")
            
            df = pd.read_csv(csv_path)
            logging.info(f"📊 Loaded dataset with {len(df)} samples")
            
            # Validate required columns
            required_cols = ['deformation_score', 'speed_estimate', 'severity_label']
            missing_cols = [col for col in required_cols if col not in df.columns]
            if missing_cols:
                raise ValueError(f"Missing required columns: {missing_cols}")
            
            # Extract features and labels
            X = df[['deformation_score', 'speed_estimate']].values
            y = df['severity_label'].values
            
            # Validate severity labels
            valid_labels = set([0, 1, 2])
            unique_labels = set(np.unique(y))
            if not unique_labels.issubset(valid_labels):
                raise ValueError(f"Invalid severity labels found: {unique_labels - valid_labels}")
            
            logging.info(f"✅ Dataset prepared: {X.shape[0]} samples, {X.shape[1]} features")
            logging.info(f"📈 Label distribution: {dict(zip(*np.unique(y, return_counts=True)))}")
            
            return X, y
            
        except Exception as e:
            logging.error(f"Error preparing dataset: {str(e)}")
            raise
    
    def prepare_dataset_from_videos(self, video_folder, labels_file):
        """
        Prepare dataset from video files and labels.
        
        Args:
            video_folder: Path to folder containing accident videos
            labels_file: CSV file with video names and severity labels
                        Format: video_name,severity_label
                               accident1.mp4,1
                               accident2.mp4,0
        """
        try:
            # Load labels
            labels_df = pd.read_csv(labels_file)
            
            features = []
            labels = []
            
            for _, row in labels_df.iterrows():
                video_name = row['video_name']
                severity_label = row['severity_label']
                
                video_path = os.path.join(video_folder, video_name)
                if not os.path.exists(video_path):
                    logging.warning(f"Video not found: {video_path}")
                    continue
                
                # Extract features from video
                deformation, speed = self._extract_features_from_video(video_path)
                
                features.append([deformation, speed])
                labels.append(severity_label)
                
                logging.info(f"Processed {video_name}: deformation={deformation:.2f}, speed={speed:.2f}")
            
            X = np.array(features)
            y = np.array(labels)
            
            # Save extracted features as CSV for future use
            df = pd.DataFrame(X, columns=['deformation_score', 'speed_estimate'])
            df['severity_label'] = y
            df.to_csv(DATASET_PATH, index=False)
            logging.info(f"💾 Features saved to {DATASET_PATH}")
            
            return X, y
            
        except Exception as e:
            logging.error(f"Error preparing dataset from videos: {str(e)}")
            raise
    
    def _extract_features_from_video(self, video_path):
        """Extract basic features from video file"""
        try:
            import cv2
            
            cap = cv2.VideoCapture(video_path)
            frames = []
            
            # Read frames
            while len(frames) < 10:  # Limit to 10 frames for speed
                ret, frame = cap.read()
                if not ret:
                    break
                frames.append(frame)
            
            cap.release()
            
            if len(frames) < 2:
                return 0.0, 0.0
            
            # Simple deformation calculation (frame difference)
            gray1 = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(frames[-1], cv2.COLOR_BGR2GRAY)
            diff = cv2.absdiff(gray1, gray2)
            deformation = np.mean(diff)
            
            # Simple speed estimation (motion between frames)
            flow = cv2.calcOpticalFlowFarneback(gray1, gray2, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
            speed = np.mean(mag) * 10  # Scale up for better range
            
            return float(deformation), float(speed)
            
        except Exception as e:
            logging.error(f"Error extracting features from {video_path}: {str(e)}")
            return 0.0, 0.0
    
    def quick_train(self, X, y, test_size=0.2):
        """
        Quick training optimized for speed (under 1 hour).
        
        Args:
            X: Feature array (n_samples, 2)
            y: Labels array (n_samples,)
            test_size: Fraction for test set
        """
        try:
            if not SKLEARN_AVAILABLE:
                raise ImportError("sklearn required for training. Install with: pip install scikit-learn pandas")
            
            start_time = datetime.now()
            logging.info(f"🚀 Starting quick training with {len(X)} samples...")
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=42, stratify=y
            )
            
            # Scale features
            if self.scaler is None:
                self.scaler = StandardScaler()
            
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train lightweight model (optimized for speed)
            self.severity_model = RandomForestClassifier(
                n_estimators=50,  # Reduced for speed
                max_depth=8,      # Reduced for speed
                random_state=42,
                n_jobs=-1,        # Use all CPU cores
                class_weight='balanced'
            )
            
            self.severity_model.fit(X_train_scaled, y_train)
            
            # Evaluate
            y_pred = self.severity_model.predict(X_test_scaled)
            accuracy = accuracy_score(y_test, y_pred)
            
            end_time = datetime.now()
            training_time = (end_time - start_time).total_seconds()
            
            # Log training results
            training_log = {
                'timestamp': end_time.isoformat(),
                'training_samples': len(X_train),
                'test_samples': len(X_test),
                'accuracy': float(accuracy),
                'training_time_seconds': training_time,
                'model_params': {
                    'n_estimators': 50,
                    'max_depth': 8
                }
            }
            
            self.training_history.append(training_log)
            
            # Save models
            self._save_models()
            
            logging.info(f"✅ Training completed in {training_time:.2f} seconds")
            logging.info(f"📊 Accuracy: {accuracy:.3f}")
            logging.info(f"🎯 Classification Report:")
            print(classification_report(y_test, y_pred, target_names=['MINOR', 'MAJOR', 'CRITICAL']))
            
            return accuracy, training_time
            
        except Exception as e:
            logging.error(f"Error during training: {str(e)}")
            raise
    
    def _save_models(self):
        """Save trained models and scaler"""
        try:
            if self.severity_model is not None:
                with open(SEVERITY_MODEL_PATH, 'wb') as f:
                    pickle.dump(self.severity_model, f)
                logging.info("💾 Severity model saved")
            
            if self.scaler is not None:
                with open(SCALER_PATH, 'wb') as f:
                    pickle.dump(self.scaler, f)
                logging.info("💾 Scaler saved")
            
            # Save training history
            with open(TRAINING_LOG_PATH, 'w') as f:
                json.dump(self.training_history, f, indent=2)
            
        except Exception as e:
            logging.error(f"Error saving models: {str(e)}")
    
    def predict_severity(self, features):
        """
        Predict severity from features.
        
        Args:
            features: List [deformation_score, speed_estimate] or [deformation, speed, ...]
        
        Returns:
            (severity_label, confidence)
        """
        try:
            # Extract first 2 features (backward compatibility)
            if len(features) >= 2:
                feature_vector = np.array([features[0], features[1]]).reshape(1, -1)
            else:
                logging.warning("Insufficient features, using defaults")
                feature_vector = np.array([[0.0, 0.0]])
            
            # Handle invalid values
            feature_vector = np.nan_to_num(feature_vector, nan=0.0, posinf=100.0, neginf=0.0)
            
            if self.severity_model is not None and self.scaler is not None:
                try:
                    # Scale features
                    scaled_features = self.scaler.transform(feature_vector)
                    
                    # Predict
                    prediction = self.severity_model.predict(scaled_features)[0]
                    probabilities = self.severity_model.predict_proba(scaled_features)[0]
                    confidence = np.max(probabilities)
                    
                    # Map to labels
                    severity_map = {0: "MINOR", 1: "MAJOR", 2: "CRITICAL"}
                    severity_label = severity_map.get(prediction, "UNKNOWN")
                    
                    return severity_label, float(confidence)
                    
                except Exception as e:
                    logging.error(f"Model prediction error: {str(e)}")
                    return self._fallback_prediction(feature_vector[0])
            else:
                return self._fallback_prediction(feature_vector[0])
                
        except Exception as e:
            logging.error(f"Prediction error: {str(e)}")
            return "UNKNOWN", 0.5
    
    def _fallback_prediction(self, features):
        """Simple rule-based fallback prediction"""
        try:
            deformation = features[0] if len(features) > 0 else 0
            speed = features[1] if len(features) > 1 else 0
            
            # Simple heuristic
            severity_score = 0.6 * deformation + 0.4 * speed
            
            if severity_score < 20:
                return "MINOR", 0.7
            elif severity_score < 50:
                return "MAJOR", 0.6
            else:
                return "CRITICAL", 0.8
                
        except Exception:
            return "MINOR", 0.5

# Global analyzer instance
_severity_analyzer = None

def get_severity_analyzer():
    """Get or create severity analyzer instance"""
    global _severity_analyzer
    if _severity_analyzer is None:
        _severity_analyzer = QuickSeverityAnalyzer()
    return _severity_analyzer

def predict_severity(features):
    """
    Main function for severity prediction - maintains backward compatibility.
    Returns (severity, injury) tuple.
    """
    try:
        analyzer = get_severity_analyzer()
        severity, confidence = analyzer.predict_severity(features)
        
        # For backward compatibility, also return injury prediction
        # Simple mapping based on severity
        injury_map = {
            "MINOR": "none",
            "MAJOR": "minor injury", 
            "CRITICAL": "major injury"
        }
        injury = injury_map.get(severity, "none")
        
        return severity, injury
        
    except Exception as e:
        logging.error(f"Severity prediction error: {str(e)}")
        return "UNKNOWN", "UNKNOWN"

def train_with_dataset(dataset_path):
    """
    Train the model with your dataset.
    
    Args:
        dataset_path: Path to CSV file with columns: deformation_score, speed_estimate, severity_label
    
    Returns:
        (accuracy, training_time)
    """
    try:
        analyzer = get_severity_analyzer()
        X, y = analyzer.prepare_dataset_from_csv(dataset_path)
        return analyzer.quick_train(X, y)
    except Exception as e:
        logging.error(f"Training error: {str(e)}")
        return 0.0, 0.0

def train_with_videos(video_folder, labels_file):
    """
    Train the model with video files.
    
    Args:
        video_folder: Path to folder containing accident videos
        labels_file: CSV file with video_name,severity_label columns
    
    Returns:
        (accuracy, training_time)
    """
    try:
        analyzer = get_severity_analyzer()
        X, y = analyzer.prepare_dataset_from_videos(video_folder, labels_file)
        return analyzer.quick_train(X, y)
    except Exception as e:
        logging.error(f"Video training error: {str(e)}")
        return 0.0, 0.0
