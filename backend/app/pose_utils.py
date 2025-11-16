import cv2
import numpy as np
import logging

# Try to import MediaPipe for pose detection
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    logging.warning("MediaPipe not available. Using fallback pose analysis.")

class PoseAnalyzer:
    """Enhanced pose analysis using MediaPipe for human pose detection"""
    
    def __init__(self):
        if MEDIAPIPE_AVAILABLE:
            self.mp_pose = mp.solutions.pose
            self.pose = self.mp_pose.Pose(
                static_image_mode=False,
                model_complexity=1,
                enable_segmentation=False,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            self.mp_drawing = mp.solutions.drawing_utils
        else:
            self.pose = None
    
    def analyze_pose(self, frame):
        """
        Extract comprehensive pose-related features for accident severity analysis.
        Returns list of pose features:
        [abnormal_pose_score, fall_detection_score, body_orientation, limb_angles, pose_confidence]
        """
        try:
            if not MEDIAPIPE_AVAILABLE or self.pose is None:
                return self._fallback_pose_analysis(frame)
            
            # Convert BGR to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.pose.process(rgb_frame)
            
            if not results.pose_landmarks:
                return [0.0, 0.0, 0.0, 0.0, 0.0]
            
            landmarks = results.pose_landmarks.landmark
            
            # Extract key pose features
            features = []
            
            # 1. Abnormal pose detection
            abnormal_score = self._detect_abnormal_pose(landmarks)
            features.append(abnormal_score)
            
            # 2. Fall detection
            fall_score = self._detect_fall(landmarks)
            features.append(fall_score)
            
            # 3. Body orientation analysis
            orientation = self._analyze_body_orientation(landmarks)
            features.append(orientation)
            
            # 4. Limb angle analysis
            limb_angle_score = self._analyze_limb_angles(landmarks)
            features.append(limb_angle_score)
            
            # 5. Overall pose confidence
            pose_confidence = self._calculate_pose_confidence(landmarks)
            features.append(pose_confidence)
            
            return features
            
        except Exception as e:
            logging.error(f"Pose analysis error: {str(e)}")
            return [0.0, 0.0, 0.0, 0.0, 0.0]
    
    def _detect_abnormal_pose(self, landmarks):
        """Detect abnormal human poses that might indicate injury"""
        try:
            # Get key body points
            nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
            left_shoulder = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
            right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
            left_hip = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP]
            right_hip = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
            
            abnormal_indicators = 0
            
            # Check for extreme body angles
            shoulder_slope = abs(left_shoulder.y - right_shoulder.y)
            if shoulder_slope > 0.1:  # Significant shoulder tilt
                abnormal_indicators += 1
            
            # Check head position relative to body
            head_body_offset = abs(nose.x - (left_shoulder.x + right_shoulder.x) / 2)
            if head_body_offset > 0.15:  # Head significantly off-center
                abnormal_indicators += 1
            
            # Check torso alignment
            torso_center_top = (left_shoulder.x + right_shoulder.x) / 2
            torso_center_bottom = (left_hip.x + right_hip.x) / 2
            torso_alignment = abs(torso_center_top - torso_center_bottom)
            if torso_alignment > 0.1:  # Twisted torso
                abnormal_indicators += 1
            
            # Normalize to 0-100 scale
            return min(abnormal_indicators * 33.33, 100.0)
            
        except Exception:
            return 0.0
    
    def _detect_fall(self, landmarks):
        """Detect if person appears to be falling or has fallen"""
        try:
            # Get key points for fall detection
            nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
            left_ankle = landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE]
            right_ankle = landmarks[self.mp_pose.PoseLandmark.RIGHT_ANKLE]
            left_wrist = landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST]
            right_wrist = landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST]
            
            fall_indicators = 0
            
            # Check if head is below feet (person upside down or fallen)
            avg_ankle_y = (left_ankle.y + right_ankle.y) / 2
            if nose.y > avg_ankle_y:
                fall_indicators += 2
            
            # Check if hands are on ground (bracing for impact)
            avg_wrist_y = (left_wrist.y + right_wrist.y) / 2
            if avg_wrist_y > avg_ankle_y - 0.1:  # Hands near ground level
                fall_indicators += 1
            
            # Check body horizontal orientation
            body_height = abs(nose.y - avg_ankle_y)
            if body_height < 0.3:  # Very compressed vertical space
                fall_indicators += 1
            
            # Normalize to 0-100 scale
            return min(fall_indicators * 25.0, 100.0)
            
        except Exception:
            return 0.0
    
    def _analyze_body_orientation(self, landmarks):
        """Analyze overall body orientation"""
        try:
            left_shoulder = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
            right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
            left_hip = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP]
            right_hip = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
            
            # Calculate body axis angle
            shoulder_center = [(left_shoulder.x + right_shoulder.x) / 2, 
                             (left_shoulder.y + right_shoulder.y) / 2]
            hip_center = [(left_hip.x + right_hip.x) / 2, 
                         (left_hip.y + right_hip.y) / 2]
            
            # Calculate angle from vertical
            dx = shoulder_center[0] - hip_center[0]
            dy = shoulder_center[1] - hip_center[1]
            angle_from_vertical = abs(np.arctan2(dx, dy)) * 180 / np.pi
            
            # Return angle (0 = upright, 90 = horizontal)
            return min(angle_from_vertical, 90.0)
            
        except Exception:
            return 0.0
    
    def _analyze_limb_angles(self, landmarks):
        """Analyze limb angles for unnatural positions"""
        try:
            # Analyze arm angles
            left_shoulder = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
            left_elbow = landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW]
            left_wrist = landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST]
            
            right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
            right_elbow = landmarks[self.mp_pose.PoseLandmark.RIGHT_ELBOW]
            right_wrist = landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST]
            
            # Calculate arm angles
            left_arm_angle = self._calculate_angle(left_shoulder, left_elbow, left_wrist)
            right_arm_angle = self._calculate_angle(right_shoulder, right_elbow, right_wrist)
            
            # Analyze leg angles
            left_hip = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP]
            left_knee = landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE]
            left_ankle = landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE]
            
            right_hip = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
            right_knee = landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE]
            right_ankle = landmarks[self.mp_pose.PoseLandmark.RIGHT_ANKLE]
            
            left_leg_angle = self._calculate_angle(left_hip, left_knee, left_ankle)
            right_leg_angle = self._calculate_angle(right_hip, right_knee, right_ankle)
            
            # Check for extreme angles (indicating potential injury)
            extreme_angles = 0
            angles = [left_arm_angle, right_arm_angle, left_leg_angle, right_leg_angle]
            
            for angle in angles:
                if angle < 30 or angle > 150:  # Very acute or very obtuse angles
                    extreme_angles += 1
            
            # Return score based on number of extreme angles
            return min(extreme_angles * 25.0, 100.0)
            
        except Exception:
            return 0.0
    
    def _calculate_angle(self, point1, point2, point3):
        """Calculate angle between three points"""
        try:
            # Convert to numpy arrays
            a = np.array([point1.x, point1.y])
            b = np.array([point2.x, point2.y])
            c = np.array([point3.x, point3.y])
            
            # Calculate vectors
            ba = a - b
            bc = c - b
            
            # Calculate angle
            cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
            angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))
            
            return np.degrees(angle)
        except Exception:
            return 90.0  # Default to 90 degrees if calculation fails
    
    def _calculate_pose_confidence(self, landmarks):
        """Calculate overall confidence of pose detection"""
        try:
            # Average visibility scores of key landmarks
            key_landmarks = [
                self.mp_pose.PoseLandmark.NOSE,
                self.mp_pose.PoseLandmark.LEFT_SHOULDER,
                self.mp_pose.PoseLandmark.RIGHT_SHOULDER,
                self.mp_pose.PoseLandmark.LEFT_HIP,
                self.mp_pose.PoseLandmark.RIGHT_HIP
            ]
            
            visibilities = [landmarks[lm].visibility for lm in key_landmarks]
            avg_confidence = np.mean(visibilities) * 100
            
            return min(max(avg_confidence, 0.0), 100.0)
            
        except Exception:
            return 0.0
    
    def _fallback_pose_analysis(self, frame):
        """Fallback pose analysis when MediaPipe is not available"""
        try:
            # Simple motion-based analysis
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect edges to estimate human-like shapes
            edges = cv2.Canny(gray, 50, 150)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if not contours:
                return [0.0, 0.0, 0.0, 0.0, 0.0]
            
            # Find largest contour (likely person)
            largest_contour = max(contours, key=cv2.contourArea)
            
            # Basic shape analysis
            area = cv2.contourArea(largest_contour)
            perimeter = cv2.arcLength(largest_contour, True)
            
            if perimeter == 0:
                return [0.0, 0.0, 0.0, 0.0, 0.0]
            
            # Circularity (4π * area / perimeter²)
            circularity = 4 * np.pi * area / (perimeter * perimeter)
            
            # Bounding box analysis
            x, y, w, h = cv2.boundingRect(largest_contour)
            aspect_ratio = w / h if h > 0 else 0
            
            # Simple heuristics for pose analysis
            abnormal_pose = max(0, (1 - circularity) * 50)  # Less circular = more abnormal
            fall_detection = max(0, (aspect_ratio - 0.5) * 100) if aspect_ratio > 0.5 else 0
            orientation = abs(aspect_ratio - 0.4) * 100  # Deviation from normal standing ratio
            
            return [
                min(abnormal_pose, 100.0),
                min(fall_detection, 100.0),
                min(orientation, 100.0),
                0.0,  # Limb angles not available
                50.0  # Default confidence
            ]
            
        except Exception as e:
            logging.error(f"Fallback pose analysis error: {str(e)}")
            return [0.0, 0.0, 0.0, 0.0, 0.0]

# Global pose analyzer instance
_pose_analyzer = None

def get_pose_analyzer():
    """Get or create pose analyzer instance"""
    global _pose_analyzer
    if _pose_analyzer is None:
        _pose_analyzer = PoseAnalyzer()
    return _pose_analyzer

def analyze_pose(frame):
    """
    Main function for pose analysis - maintains backward compatibility.
    Returns pose features for accident severity analysis.
    """
    analyzer = get_pose_analyzer()
    return analyzer.analyze_pose(frame)
