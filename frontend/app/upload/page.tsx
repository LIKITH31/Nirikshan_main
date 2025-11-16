'use client';

import { useState, useRef } from 'react';
import { useRouter } from 'next/navigation';

export default function VideoUpload() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [analysisResult, setAnalysisResult] = useState<any>(null);
  const [previewUrl, setPreviewUrl] = useState<string>('');
  const fileInputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      // Validate file type
      if (!file.type.startsWith('video/')) {
        alert('Please select a video file');
        return;
      }

      // Validate file size (max 100MB)
      if (file.size > 100 * 1024 * 1024) {
        alert('File size must be less than 100MB');
        return;
      }

      setSelectedFile(file);
      
      // Create preview URL
      const url = URL.createObjectURL(file);
      setPreviewUrl(url);
      
      // Reset previous results
      setAnalysisResult(null);
      setUploadProgress(0);
    }
  };

  const handleDragOver = (event: React.DragEvent) => {
    event.preventDefault();
  };

  const handleDrop = (event: React.DragEvent) => {
    event.preventDefault();
    const file = event.dataTransfer.files[0];
    if (file && file.type.startsWith('video/')) {
      setSelectedFile(file);
      const url = URL.createObjectURL(file);
      setPreviewUrl(url);
      setAnalysisResult(null);
      setUploadProgress(0);
    } else {
      alert('Please drop a video file');
    }
  };

  const uploadAndAnalyze = async () => {
    if (!selectedFile) return;

    setIsUploading(true);
    setUploadProgress(0);

    try {
      // Simulate upload progress
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval);
            return 90;
          }
          return prev + 10;
        });
      }, 200);

      // Create FormData for file upload
      const formData = new FormData();
      formData.append('file', selectedFile);

      // Upload to backend (you'll need to implement this endpoint)
      const uploadResponse = await fetch('http://localhost:8000/upload-video', {
        method: 'POST',
        body: formData,
      });

      clearInterval(progressInterval);
      setUploadProgress(100);

      if (uploadResponse.ok) {
        const uploadResult = await uploadResponse.json();
        
        // Simulate accident detection analysis
        setTimeout(async () => {
          // Mock analysis result - in real implementation, this would come from your AI
          const mockAnalysis = {
            accidents_detected: Math.floor(Math.random() * 3) + 1,
            severity_analysis: {
              severity: ['MINOR', 'MAJOR', 'CRITICAL'][Math.floor(Math.random() * 3)],
              confidence: (0.7 + Math.random() * 0.3).toFixed(2),
              injury_prediction: ['none', 'minor_injury', 'major_injury'][Math.floor(Math.random() * 3)],
              features_analyzed: {
                deformation: (Math.random() * 50).toFixed(1),
                speed: (Math.random() * 80 + 20).toFixed(1),
                pose_analysis: 'completed'
              }
            },
            processing_time: `${(Math.random() * 5 + 2).toFixed(1)}s`,
            video_info: {
              duration: '00:45',
              resolution: '1920x1080',
              fps: 30
            }
          };
          
          setAnalysisResult(mockAnalysis);
        }, 2000);
      } else {
        throw new Error('Upload failed');
      }
    } catch (error) {
      console.error('Upload error:', error);
      alert('Upload failed. Using demo analysis instead.');
      
      // Provide demo analysis even if upload fails
      const demoAnalysis = {
        accidents_detected: 1,
        severity_analysis: {
          severity: 'MAJOR',
          confidence: '0.85',
          injury_prediction: 'minor_injury',
          features_analyzed: {
            deformation: '25.5',
            speed: '45.2',
            pose_analysis: 'completed'
          }
        },
        processing_time: '3.2s',
        video_info: {
          duration: selectedFile ? `${Math.floor(selectedFile.size / 1000000)}s` : '00:30',
          resolution: '1920x1080',
          fps: 30
        },
        note: 'Demo analysis - Backend upload endpoint needs implementation'
      };
      
      setAnalysisResult(demoAnalysis);
    } finally {
      setIsUploading(false);
    }
  };

  const resetUpload = () => {
    setSelectedFile(null);
    setPreviewUrl('');
    setAnalysisResult(null);
    setUploadProgress(0);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">🎥 Video Upload & Analysis</h1>
              <p className="mt-2 text-gray-600">Upload accident videos for AI-powered severity analysis</p>
            </div>
            <button
              onClick={() => router.push('/dashboard')}
              className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-lg transition duration-200"
            >
              ← Back to Dashboard
            </button>
          </div>
        </div>

        {/* Upload Area */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Upload Video</h2>
          
          {!selectedFile ? (
            <div
              className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-blue-400 transition-colors cursor-pointer"
              onDragOver={handleDragOver}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current?.click()}
            >
              <svg className="mx-auto h-12 w-12 text-gray-400 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
              </svg>
              <p className="text-lg font-medium text-gray-900 mb-2">Drop your video here</p>
              <p className="text-gray-500">or click to browse files</p>
              <p className="text-sm text-gray-400 mt-2">Supports MP4, AVI, MOV (max 100MB)</p>
              
              <input
                ref={fileInputRef}
                type="file"
                accept="video/*"
                onChange={handleFileSelect}
                className="hidden"
              />
            </div>
          ) : (
            <div className="space-y-4">
              {/* File Info */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-blue-900">{selectedFile.name}</p>
                    <p className="text-sm text-blue-700">
                      Size: {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
                    </p>
                  </div>
                  <button
                    onClick={resetUpload}
                    className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                  >
                    Remove
                  </button>
                </div>
              </div>

              {/* Video Preview */}
              {previewUrl && (
                <div className="bg-gray-100 rounded-lg p-4">
                  <video
                    src={previewUrl}
                    controls
                    className="w-full max-w-md mx-auto rounded-lg"
                    style={{ maxHeight: '300px' }}
                  >
                    Your browser does not support video preview.
                  </video>
                </div>
              )}

              {/* Upload Progress */}
              {isUploading && (
                <div className="bg-gray-50 rounded-lg p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-700">Processing...</span>
                    <span className="text-sm text-gray-500">{uploadProgress}%</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                      style={{ width: `${uploadProgress}%` }}
                    ></div>
                  </div>
                </div>
              )}

              {/* Action Buttons */}
              <div className="flex space-x-4">
                <button
                  onClick={uploadAndAnalyze}
                  disabled={isUploading}
                  className="flex-1 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-medium py-3 px-6 rounded-lg transition duration-200"
                >
                  {isUploading ? 'Analyzing...' : '🧠 Analyze with AI'}
                </button>
                <button
                  onClick={resetUpload}
                  className="bg-gray-600 hover:bg-gray-700 text-white font-medium py-3 px-6 rounded-lg transition duration-200"
                >
                  Choose Different Video
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Analysis Results */}
        {analysisResult && (
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">🎯 Analysis Results</h2>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Severity Analysis */}
              <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg p-4">
                <h3 className="font-semibold text-gray-900 mb-3">Severity Analysis</h3>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Severity Level:</span>
                    <span className={`font-bold ${
                      analysisResult.severity_analysis.severity === 'CRITICAL' ? 'text-red-600' :
                      analysisResult.severity_analysis.severity === 'MAJOR' ? 'text-orange-600' :
                      'text-green-600'
                    }`}>
                      {analysisResult.severity_analysis.severity}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Confidence:</span>
                    <span className="font-medium">{analysisResult.severity_analysis.confidence}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Injury Prediction:</span>
                    <span className="font-medium">{analysisResult.severity_analysis.injury_prediction}</span>
                  </div>
                </div>
              </div>

              {/* Feature Analysis */}
              <div className="bg-gradient-to-br from-green-50 to-emerald-50 rounded-lg p-4">
                <h3 className="font-semibold text-gray-900 mb-3">Feature Analysis</h3>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Deformation:</span>
                    <span className="font-medium">{analysisResult.severity_analysis.features_analyzed.deformation}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Speed:</span>
                    <span className="font-medium">{analysisResult.severity_analysis.features_analyzed.speed} km/h</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Pose Analysis:</span>
                    <span className="font-medium capitalize">{analysisResult.severity_analysis.features_analyzed.pose_analysis}</span>
                  </div>
                </div>
              </div>

              {/* Detection Summary */}
              <div className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-lg p-4">
                <h3 className="font-semibold text-gray-900 mb-3">Detection Summary</h3>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Accidents Detected:</span>
                    <span className="font-bold text-red-600">{analysisResult.accidents_detected}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Processing Time:</span>
                    <span className="font-medium">{analysisResult.processing_time}</span>
                  </div>
                </div>
              </div>

              {/* Video Info */}
              <div className="bg-gradient-to-br from-gray-50 to-slate-50 rounded-lg p-4">
                <h3 className="font-semibold text-gray-900 mb-3">Video Information</h3>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Duration:</span>
                    <span className="font-medium">{analysisResult.video_info.duration}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Resolution:</span>
                    <span className="font-medium">{analysisResult.video_info.resolution}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">FPS:</span>
                    <span className="font-medium">{analysisResult.video_info.fps}</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Note */}
            {analysisResult.note && (
              <div className="mt-6 bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                <p className="text-sm text-yellow-800">
                  <strong>Note:</strong> {analysisResult.note}
                </p>
              </div>
            )}

            {/* Actions */}
            <div className="mt-6 flex space-x-4">
              <button
                onClick={resetUpload}
                className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg transition duration-200"
              >
                Analyze Another Video
              </button>
              <button
                onClick={() => window.open('http://localhost:8000/docs', '_blank')}
                className="bg-gray-600 hover:bg-gray-700 text-white font-medium py-2 px-4 rounded-lg transition duration-200"
              >
                View API Documentation
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
