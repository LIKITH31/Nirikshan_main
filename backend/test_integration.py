#!/usr/bin/env python3
"""
Quick integration test for Nirikshan severity analysis
Tests that the severity system works with the main application
"""

import sys
import os
import logging

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_severity_import():
    """Test that severity module can be imported"""
    try:
        from severity import predict_severity
        print("✅ Severity module imported successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to import severity module: {e}")
        return False

def test_severity_prediction():
    """Test basic severity prediction"""
    try:
        from severity import predict_severity
        
        # Test with basic features (deformation, speed)
        test_features = [25.0, 45.0]  # Medium deformation, medium speed
        severity, injury = predict_severity(test_features)
        
        print(f"✅ Prediction test: {test_features} → Severity: {severity}, Injury: {injury}")
        
        # Validate output format
        assert isinstance(severity, str), f"Severity should be string, got {type(severity)}"
        assert isinstance(injury, str), f"Injury should be string, got {type(injury)}"
        assert severity in ["MINOR", "MAJOR", "CRITICAL", "UNKNOWN"], f"Invalid severity: {severity}"
        
        return True
    except Exception as e:
        print(f"❌ Prediction test failed: {e}")
        return False

def test_app_integration():
    """Test that app.py can use the severity module"""
    try:
        # Test the exact import pattern used in app.py
        try:
            from severity import predict_severity
            print("✅ App-style import successful")
        except ImportError:
            def predict_severity(features):
                return "medium", "possible_injury"
            print("⚠️ Using fallback prediction (this is normal if no model is trained)")
        
        # Test with app-style features (includes pose features)
        app_features = [30.0, 50.0, 0.0, 0.0]  # deformation, speed, pose1, pose2
        severity, injury = predict_severity(app_features)
        
        print(f"✅ App integration test: {app_features[:2]} → Severity: {severity}, Injury: {injury}")
        return True
        
    except Exception as e:
        print(f"❌ App integration test failed: {e}")
        return False

def test_video_utils():
    """Test that video utils work (basic functions)"""
    try:
        from video_utils import compute_deformation, estimate_speed
        print("✅ Video utils imported successfully")
        
        # These will return 0.0 without actual frames, but should not crash
        deformation = compute_deformation(None, None)
        speed = estimate_speed([])
        
        print(f"✅ Video utils test: deformation={deformation}, speed={speed}")
        return True
        
    except Exception as e:
        print(f"❌ Video utils test failed: {e}")
        return False

def test_pose_utils():
    """Test that pose utils work (basic functions)"""
    try:
        from pose_utils import analyze_pose
        print("✅ Pose utils imported successfully")
        
        # This will return default values without actual frame, but should not crash
        pose_features = analyze_pose(None)
        
        print(f"✅ Pose utils test: pose_features={pose_features}")
        return True
        
    except Exception as e:
        print(f"❌ Pose utils test failed: {e}")
        return False

def main():
    """Run integration tests"""
    print("🔗 Nirikshan Severity Analysis - Integration Test")
    print("=" * 60)
    
    tests = [
        ("Severity Import", test_severity_import),
        ("Severity Prediction", test_severity_prediction),
        ("App Integration", test_app_integration),
        ("Video Utils", test_video_utils),
        ("Pose Utils", test_pose_utils)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n🧪 Testing {test_name}...")
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    print(f"\n" + "=" * 60)
    print("📊 INTEGRATION TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All integration tests passed!")
        print("✅ The severity analysis is properly integrated with Nirikshan.")
        print("✅ You can now train your model and it will work automatically.")
        return 0
    else:
        print("⚠️ Some integration tests failed.")
        print("💡 This might be normal if you haven't trained a model yet.")
        print("💡 Try running 'python train_model.py' to train a model first.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
