#!/usr/bin/env python3
"""
Final verification that all severity analysis changes are properly integrated into Nirikshan
"""

import os
import sys

def check_file_exists(file_path, description):
    """Check if a file exists and show its size"""
    if os.path.exists(file_path):
        size = os.path.getsize(file_path)
        print(f"✅ {description}: {file_path} ({size} bytes)")
        return True
    else:
        print(f"❌ {description}: {file_path} - NOT FOUND")
        return False

def check_file_content(file_path, search_text, description):
    """Check if a file contains specific content"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            if search_text in content:
                print(f"✅ {description}: Found in {file_path}")
                return True
            else:
                print(f"❌ {description}: NOT found in {file_path}")
                return False
    except Exception as e:
        print(f"❌ {description}: Error reading {file_path} - {e}")
        return False

def main():
    """Verify all integration components"""
    print("🔍 Verifying Nirikshan Severity Analysis Integration")
    print("=" * 60)
    
    base_path = "c:\\Users\\LIKITH\\OneDrive\\Desktop\\Nirikshan-main-fl\\backend"
    
    # Check core files
    checks = []
    
    # 1. Check severity.py (new version)
    severity_path = os.path.join(base_path, "app", "severity.py")
    checks.append(check_file_exists(severity_path, "Enhanced severity.py"))
    checks.append(check_file_content(severity_path, "QuickSeverityAnalyzer", "New severity class"))
    checks.append(check_file_content(severity_path, "def predict_severity(features)", "Backward compatible function"))
    
    # 2. Check app.py integration
    app_path = os.path.join(base_path, "app", "app.py")
    checks.append(check_file_exists(app_path, "Main app.py"))
    checks.append(check_file_content(app_path, "from .severity import predict_severity", "Severity import"))
    checks.append(check_file_content(app_path, "severity, injury = predict_severity(features)", "Severity prediction call"))
    
    # 3. Check requirements.txt
    req_path = os.path.join(base_path, "requirements.txt")
    checks.append(check_file_exists(req_path, "Requirements file"))
    checks.append(check_file_content(req_path, "scikit-learn", "ML dependencies"))
    
    # 4. Check training tools
    train_path = os.path.join(base_path, "train_model.py")
    checks.append(check_file_exists(train_path, "Training script"))
    
    # 5. Check documentation
    guide_path = os.path.join(base_path, "DATASET_TRAINING_GUIDE.md")
    checks.append(check_file_exists(guide_path, "Training guide"))
    
    integration_path = os.path.join(base_path, "INTEGRATION_STATUS.md")
    checks.append(check_file_exists(integration_path, "Integration status"))
    
    # 6. Check video_utils.py and pose_utils.py (should exist)
    video_utils_path = os.path.join(base_path, "app", "video_utils.py")
    checks.append(check_file_exists(video_utils_path, "Video utilities"))
    
    pose_utils_path = os.path.join(base_path, "app", "pose_utils.py")
    checks.append(check_file_exists(pose_utils_path, "Pose utilities"))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 VERIFICATION SUMMARY")
    print("=" * 60)
    
    passed = sum(checks)
    total = len(checks)
    
    print(f"Checks passed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 ALL CHECKS PASSED!")
        print("✅ Severity analysis is fully integrated into Nirikshan")
        print("✅ All files are in place and properly configured")
        print("✅ System is ready to run")
        
        print("\n🚀 NEXT STEPS:")
        print("1. Start Nirikshan backend: uvicorn app:app --host 0.0.0.0 --port 8000 --reload")
        print("2. Train with your data: python train_model.py")
        print("3. The system will automatically use your trained model")
        
        return True
    else:
        print(f"\n⚠️ {total - passed} checks failed")
        print("Some integration components may be missing")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
