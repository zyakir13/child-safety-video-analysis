#!/usr/bin/env python3
import os
import sys
import argparse

# Fix Unicode encoding issues on Windows
import builtins
_original_print = builtins.print

def safe_print(*args, **kwargs):
    """Safe print function that handles Unicode encoding errors"""
    try:
        _original_print(*args, **kwargs)
    except UnicodeEncodeError:
        safe_args = []
        for arg in args:
            if isinstance(arg, str):
                safe_arg = ''.join(char for char in arg if ord(char) < 127)
                safe_args.append(safe_arg)
            else:
                safe_args.append(arg)
        _original_print(*safe_args, **kwargs)

builtins.print = safe_print

from motion_detector import analyze_video_for_motion
from motion_grouper import MotionGrouper
from frame_sampler import FrameSampler
from image_compositor import ImageCompositor
from chatgpt_analyzer import ChatGPTAnalyzer
from result_formatter import ResultFormatter

def main():
    parser = argparse.ArgumentParser(description='Analyze video footage for violence toward children')
    parser.add_argument('video_path', help='Path to the video file')
    parser.add_argument('--api-key', required=True, help='OpenAI API key')
    parser.add_argument('--max-sequences', type=int, default=10, help='Maximum sequences to analyze (default: 10)')
    parser.add_argument('--output', help='Output JSON file path (optional)')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.video_path):
        print(f"Error: Video file not found: {args.video_path}")
        return 1
    
    print(f"🎬 Analyzing video: {os.path.basename(args.video_path)}")
    print("🔍 Step 1: Detecting motion in video...")
    
    try:
        motion_timestamps, fps = analyze_video_for_motion(args.video_path)
        print(f"✅ Found {len(motion_timestamps)} motion events")
        
        if not motion_timestamps:
            print("❌ No motion detected in video. Nothing to analyze.")
            return 0
        
        # Note: We'll limit analysis windows, not raw motion timestamps
        # since we need all timestamps to properly group motion segments
        
        print("📸 Step 2: Grouping motion into analysis windows...")
        
        # Get video duration for window creation
        import cv2
        cap = cv2.VideoCapture(args.video_path)
        video_fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        video_duration = total_frames / video_fps
        cap.release()
        
        # Group motion timestamps and create non-overlapping windows
        grouper = MotionGrouper()
        motion_segments = grouper.group_motion_timestamps(motion_timestamps)
        analysis_windows = grouper.create_analysis_windows(motion_segments, video_duration, motion_timestamps)
        
        if not analysis_windows:
            print("❌ No valid analysis windows found. Motion segments too short.")
            # Create output directory and save empty results
            os.makedirs('output', exist_ok=True)
            formatter = ResultFormatter()
            formatter.set_video_metadata(args.video_path)
            output_path = formatter.save_results(args.output)
            print(f"📄 Empty results saved to: {output_path}")
            return 0
        
        print(f"✅ Created {len(analysis_windows)} non-overlapping analysis windows")
        
        # Apply max_sequences limit to analysis windows
        if len(analysis_windows) > args.max_sequences:
            print(f"   📝 Limiting to first {args.max_sequences} windows (--max-sequences)")
            analysis_windows = analysis_windows[:args.max_sequences]
        
        print("📸 Step 3: Extracting frame sequences...")
        sampler = FrameSampler()
        frame_sequences = sampler.extract_frame_sequences(args.video_path, analysis_windows)
        
        # Count normal vs split sequences for reporting
        normal_sequences = len([seq for seq in frame_sequences if not seq.get('is_split_window', False)])
        split_sequences = len([seq for seq in frame_sequences if seq.get('is_split_window', False)])
        
        print(f"✅ Extracted {len(frame_sequences)} sequences total")
        if split_sequences > 0:
            print(f"   📊 Breakdown: {normal_sequences} normal + {split_sequences} high-motion split sequences")
        else:
            print(f"   📊 All sequences are normal (no high-motion splits detected)")
        
        # Create output directory 
        os.makedirs('output', exist_ok=True)
        
        if not frame_sequences:
            print("❌ No valid frame sequences found. Creating empty results file...")
            formatter = ResultFormatter()
            formatter.set_video_metadata(args.video_path)
            output_path = formatter.save_results(args.output)
            print(f"📄 Empty results saved to: {output_path}")
            return 0
        
        print("🖼️ Step 4: Creating composite images...")
        
        compositor = ImageCompositor()
        analyzer = ChatGPTAnalyzer(args.api_key)
        formatter = ResultFormatter()
        formatter.set_video_metadata(args.video_path)
        
        # Clear context history for new video
        compositor.clear_context_history()
        
        sequences_processed = 0
        sequences_failed = 0
        
        print(f"   📊 MAIN PROCESSING: Starting analysis of {len(frame_sequences)} frame sequences...")
        
        for i, sequence in enumerate(frame_sequences):
            sequence_type = "SPLIT HIGH-MOTION" if sequence.get('is_split_window', False) else "NORMAL"
            sampling_fps = sequence.get('sampling_fps', 4)
            
            print(f"   Processing {sequence_type} sequence {i+1}/{len(frame_sequences)} ({sequence['start_time']:.1f}s-{sequence['end_time']:.1f}s)")
            print(f"      Sampling: {sampling_fps} FPS, {len(sequence['frames'])} frames")
            
            if sequence.get('is_split_window', False):
                parent_window = sequence.get('parent_window', 'unknown')
                motion_intensity = sequence.get('motion_intensity', 0)
                print(f"      🔥 Split from: {parent_window} (intensity: {motion_intensity:.1f} events/sec)")
            
            try:
                # Create composite image
                composite_path = compositor.create_composite(sequence)
                
                # Generate analysis prompt
                prompt = compositor.create_analysis_prompt(sequence)
                
                # Analyze with ChatGPT
                api_response = analyzer.analyze_composite_image(composite_path, prompt)
                
                # Process response and update context
                api_response = compositor.process_analysis_response(api_response, sequence)
                
                # Add to results (now includes composite image path for debugging)
                formatter.add_analysis_result(sequence, api_response, composite_path)
                
                sequences_processed += 1
                print(f"      ✅ SEQUENCE COMPLETED: Analysis successful")
                
            except Exception as e:
                print(f"      ❌ SEQUENCE FAILED: Error during processing")
                print(f"         Error: {str(e)}")
                print(f"         Sequence: {sequence['start_time']:.1f}s-{sequence['end_time']:.1f}s")
                sequences_failed += 1
                # Continue with next sequence instead of crashing
        
        print("📊 Step 5: Generating results...")
        
        # Print comprehensive processing summary
        total_sequences = len(frame_sequences)
        print(f"   📊 MAIN PROCESSING SUMMARY:")
        print(f"      Input sequences from frame sampler: {total_sequences}")
        print(f"      ✅ Sequences successfully analyzed: {sequences_processed}")
        print(f"      ❌ Sequences failed during processing: {sequences_failed}")
        print(f"      📈 Processing success rate: {sequences_processed}/{total_sequences} ({100*sequences_processed/max(1,total_sequences):.1f}%)")
        
        if sequences_failed > 0:
            print(f"      ⚠️ WARNING: {sequences_failed} sequences failed during API/processing!")
        
        # Save results
        output_path = formatter.save_results(args.output)
        
        # Print summary
        print("\n" + "="*50)
        print("🔍 ANALYSIS COMPLETE")
        print("="*50)
        print(formatter.get_summary_text())
        print(f"\n📄 Full results saved to: {output_path}")
        
        return 0
        
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        return 1

if __name__ == "__main__":
    exit(main())