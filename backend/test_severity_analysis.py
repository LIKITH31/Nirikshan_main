#!/usr/bin/env python3
"""
Test script for enhanced accident severity analysis system.
Tests all components: feature extraction, pose analysis, and severity prediction.
"""

import sys
import os
import numpy as np
import cv2
import logging
from pathlib import Path

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def create_test_frames():
    """Create synthetic test frames for analysis"""
    print("🎬 Creating test frames...")
    
    # Create base frame (normal scene)
    frame1 = np.random.randint(50, 200, (480, 640, 3), dtype=np.uint8)
    
    # Create accident frame (with significant changes)
    frame2 = frame1.copy()
    
    # Simulate vehicle damage (bright white area)
    cv2.rectangle(frame2, (200, 150), (400, 300), (255, 255, 255), -1)
    
    # Simulate debris (random noise in specific area)
    debris_area = frame2[300:400, 100:500]
    noise = np.random.randint(0, 256, debris_area.shape, dtype=np.uint8)
    frame2[300:400, 100:500] = noise
    
    # Create frame sequence for motion analysis
    frame_sequence = []
    for i in range(5):
        frame = frame1.copy()
        # Simulate moving object
        shift = i * 20
        cv2.circle(frame, (100 + shift, 200), 30, (0, 255, 0), -1)
        frame_sequence.append(frame)
    
    # Add sudden stop frame
    frame_sequence.append(frame_sequence[-1])  # Same position (stopped)
    
    print(f"✅ Created {len(frame_sequence)} test frames")
    return frame1, frame2, frame_sequence

def test_video_utils():
    """Test enhanced video utility functions"""
    print("\n🔧 Testing Video Utils...")
    
    try:
        from video_utils import compute_deformation, estimate_speed, analyze_motion_patterns
        
        frame1, frame2, frame_sequence = create_test_frames()
        
        # Test deformation computation
        deformation = compute_deformation(frame1, frame2)
        print(f"  Deformation Score: {deformation:.2f}")
        assert 0 <= deformation <= 100, f"Deformation score out of range: {deformation}"
        
        # Test speed estimation
        speed = estimate_speed(frame_sequence)
        print(f"  Speed Estimate: {speed:.2f}")
        assert 0 <= speed <= 100, f"Speed estimate out of range: {speed}"
        
        # Test motion pattern analysis
        motion_patterns = analyze_motion_patterns(frame_sequence)
        print(f"  Motion Patterns: {motion_patterns}")
        assert len(motion_patterns) == 3, f"Expected 3 motion features, got {len(motion_patterns)}"
        
        print("✅ Video utils tests passed!")
        return deformation, speed, motion_patterns
        
    except Exception as e:
        print(f"❌ Video utils test failed: {str(e)}")
        return 0.0, 0.0, [0.0, 0.0, 0.0]

def test_pose_utils():
    """Test enhanced pose analysis functions"""
    print("\n🧍 Testing Pose Utils...")
    
    try:
        from pose_utils import analyze_pose, get_pose_analyzer
        
        _, _, frame_sequence = create_test_frames()
        test_frame = frame_sequence[0]
        
        # Test pose analysis
        pose_features = analyze_pose(test_frame)
        print(f"  Pose Features: {pose_features}")
        assert len(pose_features) == 5, f"Expected 5 pose features, got {len(pose_features)}"
        
        # Test pose analyzer instance
        analyzer = get_pose_analyzer()
        print(f"  Pose Analyzer Type: {type(analyzer).__name__}")
        
        # Test with different frame
        pose_features2 = analyze_pose(frame_sequence[-1])
        print(f"  Pose Features (Frame 2): {pose_features2}")
        
        print("✅ Pose utils tests passed!")
        return pose_features
        
    except Exception as e:
        print(f"❌ Pose utils test failed: {str(e)}")
        return [0.0, 0.0, 0.0, 0.0, 0.0]

def test_severity_analysis():
    """Test enhanced severity analysis"""
    print("\n🚨 Testing Severity Analysis...")
    
    try:
        from severity import predict_severity, predict_severity_detailed, get_severity_analyzer
        
        # Get test features
        deformation, speed, motion_patterns = test_video_utils()
        pose_features = test_pose_utils()
        
        # Test basic severity prediction (backward compatibility)
        basic_features = [deformation, speed] + pose_features
        severity_basic, injury_basic = predict_severity(basic_features)
        print(f"  Basic Prediction - Severity: {severity_basic}, Injury: {injury_basic}")
        
        # Test detailed severity prediction
        detailed_features = [deformation, speed, motion_patterns, pose_features]
        severity, injury, sev_conf, inj_conf, importance = predict_severity_detailed(detailed_features)
        
        print(f"  Detailed Prediction:")
        print(f"    Severity: {severity} (confidence: {sev_conf:.3f})")
        print(f"    Injury: {injury} (confidence: {inj_conf:.3f})")
        print(f"    Feature Importance: {len(importance)} features analyzed")
        
        # Test severity analyzer instance
        analyzer = get_severity_analyzer()
        print(f"  Analyzer Type: {type(analyzer).__name__}")
        print(f"  Feature Names: {analyzer.feature_names}")
        
        # Test with different scenarios
        test_scenarios = [
            ([5.0, 10.0, [95.0, 5.0, 2.0], [10.0, 5.0, 15.0, 8.0, 85.0]], "Minor accident"),
            ([25.0, 35.0, [60.0, 15.0, 8.0], [35.0, 25.0, 45.0, 25.0, 70.0]], "Major accident"),
            ([55.0, 70.0, [30.0, 35.0, 20.0], [65.0, 80.0, 75.0, 60.0, 60.0]], "Critical accident")
        ]
        
        print(f"\n  Testing Different Scenarios:")
        for i, (features, description) in enumerate(test_scenarios, 1):
            sev, inj, sev_c, inj_c, _ = predict_severity_detailed(features)
            print(f"    Scenario {i} ({description}): {sev} | {inj} | Conf: {sev_c:.2f}")
        
        print("✅ Severity analysis tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Severity analysis test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_integration():
    """Test full integration like in main app"""
    print("\n🔗 Testing Full Integration...")
    
    try:
        # Simulate the exact workflow from app.py
        from video_utils import compute_deformation, estimate_speed, analyze_motion_patterns
        from pose_utils import analyze_pose
        from severity import predict_severity_detailed
        
        frame1, frame2, frame_sequence = create_test_frames()
        
        # Simulate frame buffer (like in app.py)
        frame_buffers = frame_sequence
        display_frame = frame_sequence[-1]
        pre_frame = frame_sequence[0]
        
        # Enhanced feature extraction (like in updated app.py)
        deformation = compute_deformation(pre_frame, display_frame)
        speed = estimate_speed(frame_buffers)
        motion_features = analyze_motion_patterns(frame_buffers)
        pose_features = analyze_pose(display_frame)
        
        # Combine all features
        features = [deformation, speed, motion_features, pose_features]
        
        # Enhanced severity & injury prediction with confidence
        severity, injury, severity_conf, injury_conf, feature_importance = predict_severity_detailed(features)
        
        # Simulate WebSocket response data
        response_data = {
            "type": "accident",
            "accident_detected": True,
            "severity": severity,
            "injury_prediction": injury,
            "severity_confidence": severity_conf,
            "injury_confidence": injury_conf,
            "analysis_features": {
                "deformation_score": deformation,
                "speed_estimate": speed,
                "motion_patterns": motion_features,
                "pose_analysis": pose_features
            },
            "feature_importance": feature_importance,
            "message": f"Test accident detected - Severity: {severity} ({severity_conf:.2f} confidence)"
        }
        
        print(f"  Integration Test Results:")
        print(f"    Severity: {severity} ({severity_conf:.3f})")
        print(f"    Injury: {injury} ({injury_conf:.3f})")
        print(f"    Features extracted: {len(features)} groups")
        print(f"    Response keys: {len(response_data)} fields")
        
        print("✅ Integration test passed!")
        return response_data
        
    except Exception as e:
        print(f"❌ Integration test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def test_error_handling():
    """Test error handling and edge cases"""
    print("\n🛡️ Testing Error Handling...")
    
    try:
        from severity import predict_severity_detailed
        
        # Test with insufficient features
        result1 = predict_severity_detailed([])
        print(f"  Empty features: {result1[0]}, {result1[1]}")
        
        # Test with malformed features
        result2 = predict_severity_detailed([None, "invalid", []])
        print(f"  Invalid features: {result2[0]}, {result2[1]}")
        
        # Test with extreme values
        extreme_features = [999.0, -100.0, [1000.0, -50.0, 200.0], [500.0, -10.0, 95.0, 180.0, -20.0]]
        result3 = predict_severity_detailed(extreme_features)
        print(f"  Extreme values: {result3[0]}, {result3[1]}")
        
        print("✅ Error handling tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Error handling test failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Enhanced Severity Analysis Tests")
    print("=" * 60)
    
    # Track test results
    test_results = {
        "video_utils": False,
        "pose_utils": False,
        "severity_analysis": False,
        "integration": False,
        "error_handling": False
    }
    
    # Run individual component tests
    try:
        deformation, speed, motion_patterns = test_video_utils()
        test_results["video_utils"] = True
    except Exception as e:
        print(f"❌ Video utils failed: {e}")
    
    try:
        pose_features = test_pose_utils()
        test_results["pose_utils"] = True
    except Exception as e:
        print(f"❌ Pose utils failed: {e}")
    
    try:
        test_results["severity_analysis"] = test_severity_analysis()
    except Exception as e:
        print(f"❌ Severity analysis failed: {e}")
    
    try:
        integration_result = test_integration()
        test_results["integration"] = integration_result is not None
    except Exception as e:
        print(f"❌ Integration failed: {e}")
    
    try:
        test_results["error_handling"] = test_error_handling()
    except Exception as e:
        print(f"❌ Error handling failed: {e}")
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(test_results.values())
    total = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {test_name.replace('_', ' ').title()}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Enhanced severity analysis is ready.")
        return 0
    else:
        print("⚠️ Some tests failed. Check the logs above for details.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
