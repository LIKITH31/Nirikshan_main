import cv2
import numpy as np
import logging

def compute_deformation(frame1, frame2):
    """
    Enhanced vehicle deformation analysis between two frames.
    Uses multiple techniques: pixel differences, edge detection, and structural similarity.
    Returns a comprehensive deformation score (0-100).
    """
    try:
        if frame1 is None or frame2 is None:
            return 0.0
            
        # Convert to grayscale
        gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
        
        # 1. Basic pixel difference
        diff = cv2.absdiff(gray1, gray2)
        pixel_diff_score = np.mean(diff)
        
        # 2. Edge-based deformation detection
        edges1 = cv2.Canny(gray1, 50, 150)
        edges2 = cv2.Canny(gray2, 50, 150)
        edge_diff = cv2.absdiff(edges1, edges2)
        edge_score = np.mean(edge_diff)
        
        # 3. Structural similarity (inverse for deformation)
        # Calculate mean squared error as a simple structural measure
        mse = np.mean((gray1.astype(float) - gray2.astype(float)) ** 2)
        structural_score = min(mse / 100.0, 100.0)  # Normalize to 0-100
        
        # 4. Contour-based analysis
        contours1, _ = cv2.findContours(edges1, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours2, _ = cv2.findContours(edges2, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Compare number and area of contours
        area1 = sum(cv2.contourArea(c) for c in contours1)
        area2 = sum(cv2.contourArea(c) for c in contours2)
        contour_diff = abs(area1 - area2) / max(area1 + area2, 1)
        
        # Combine scores with weights
        deformation_score = (
            0.3 * pixel_diff_score +
            0.3 * edge_score +
            0.2 * structural_score +
            0.2 * contour_diff * 100
        )
        
        # Normalize to 0-100 range
        return min(max(deformation_score, 0.0), 100.0)
        
    except Exception as e:
        logging.error(f"Deformation computation error: {str(e)}")
        return 0.0

def estimate_speed(frames):
    """
    Enhanced speed estimation using multiple optical flow techniques.
    Returns estimated speed magnitude (0-100 scale).
    """
    try:
        if len(frames) < 2:
            return 0.0
            
        speeds = []
        
        # Process multiple frame pairs for better accuracy
        for i in range(len(frames) - 1):
            prev = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY)
            curr = cv2.cvtColor(frames[i + 1], cv2.COLOR_BGR2GRAY)
            
            # 1. Farneback optical flow
            flow = cv2.calcOpticalFlowFarneback(
                prev, curr, None, 0.5, 3, 15, 3, 5, 1.2, 0
            )
            mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
            
            # 2. Focus on high-motion areas (likely vehicles)
            # Use threshold to filter out noise
            motion_threshold = np.percentile(mag, 85)  # Top 15% of motion
            significant_motion = mag[mag > motion_threshold]
            
            if len(significant_motion) > 0:
                frame_speed = np.mean(significant_motion)
            else:
                frame_speed = np.mean(mag)
                
            speeds.append(frame_speed)
        
        if not speeds:
            return 0.0
            
        # Calculate final speed estimate
        avg_speed = np.mean(speeds)
        max_speed = np.max(speeds)
        
        # Combine average and peak speeds
        speed_estimate = 0.7 * avg_speed + 0.3 * max_speed
        
        # Normalize to 0-100 scale (adjust multiplier based on your data)
        normalized_speed = min(speed_estimate * 2.0, 100.0)
        
        return float(normalized_speed)
        
    except Exception as e:
        logging.error(f"Speed estimation error: {str(e)}")
        return 0.0

def analyze_motion_patterns(frames):
    """
    Analyze motion patterns to detect sudden stops, direction changes, etc.
    Returns motion pattern features.
    """
    try:
        if len(frames) < 3:
            return [0.0, 0.0, 0.0]
            
        motion_vectors = []
        
        for i in range(len(frames) - 1):
            prev = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY)
            curr = cv2.cvtColor(frames[i + 1], cv2.COLOR_BGR2GRAY)
            
            flow = cv2.calcOpticalFlowFarneback(
                prev, curr, None, 0.5, 3, 15, 3, 5, 1.2, 0
            )
            
            # Calculate dominant motion direction and magnitude
            mag, angle = cv2.cartToPolar(flow[..., 0], flow[..., 1])
            dominant_mag = np.percentile(mag, 90)
            dominant_angle = np.mean(angle[mag > np.percentile(mag, 75)])
            
            motion_vectors.append([dominant_mag, dominant_angle])
        
        motion_vectors = np.array(motion_vectors)
        
        if len(motion_vectors) == 0:
            return [0.0, 0.0, 0.0]
        
        # Feature 1: Motion consistency (low = sudden changes)
        mag_variance = np.var(motion_vectors[:, 0])
        motion_consistency = 1.0 / (1.0 + mag_variance)
        
        # Feature 2: Direction changes
        if len(motion_vectors) > 1:
            angle_diffs = np.diff(motion_vectors[:, 1])
            direction_changes = np.sum(np.abs(angle_diffs) > np.pi/4)  # Significant direction changes
        else:
            direction_changes = 0
        
        # Feature 3: Sudden stops (rapid magnitude decrease)
        sudden_stops = 0
        if len(motion_vectors) > 1:
            mag_diffs = np.diff(motion_vectors[:, 0])
            sudden_stops = np.sum(mag_diffs < -np.std(motion_vectors[:, 0]))
        
        return [
            float(motion_consistency * 100),
            float(min(direction_changes * 10, 100)),
            float(min(sudden_stops * 20, 100))
        ]
        
    except Exception as e:
        logging.error(f"Motion pattern analysis error: {str(e)}")
        return [0.0, 0.0, 0.0]
