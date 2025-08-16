# Video Violence Detection System

An intelligent system that analyzes video footage to detect potential violence toward children in kindergarten environments using advanced motion detection and AI-powered analysis.

## Features

- **Smart Motion Detection**: Configurable sensitivity with noise filtering and motion enhancement
- **High-Quality Analysis**: 8 FPS extraction with 8-frame composite images (1×8 horizontal timeline)
- **Enhanced Image Quality**: 600×450px frames (doubled resolution) for better detail detection
- **Context Chaining**: Scene context passed between sequences for temporal understanding
- **Motion Enhancement**: Red bounding rectangles around motion areas (no content obstruction)
- **High-Motion Splitting**: Automatic splitting of intense motion periods for closer inspection
- **Robust JSON Parsing**: Handles various ChatGPT response formats including markdown code blocks
- **Comprehensive Logging**: Detailed progress tracking and motion analysis reports

## Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Get your OpenAI API key** from https://platform.openai.com/api-keys

## Usage

### Quick Start with Example Video
Test the system with the included example video:
```bash
python main.py Aragon_m_from_202508151925_tw0q6.mp4 --api-key YOUR_OPENAI_API_KEY
```

**Expected output for example video:**
- **Video Duration**: 8 seconds
- **Motion Detected**: ~105 motion events (1.12s to 6.50s)
- **Analysis Windows**: 6 windows created (some split due to high motion)
- **Processing Time**: ~2-3 minutes depending on API response times
- **Result**: Violence detected with high confidence in later sequences
- **Files Created**: 
  - `output/analysis_results_[timestamp].json` - Full analysis report
  - `output/composite_*.jpg` - 6 composite images showing frame sequences
- **Cost**: Approximately $0.05-0.08 in OpenAI API usage

### Basic Analysis
```bash
python main.py path/to/your/video.mp4 --api-key YOUR_OPENAI_API_KEY
```

### Advanced Options
```bash
python main.py video.mp4 --api-key YOUR_OPENAI_API_KEY --max-sequences 10 --output custom_results.json
```

### Command Line Arguments
- `video_path` - Path to the video file (required)
- `--api-key` - OpenAI API key (required)
- `--max-sequences N` - Limit analysis to first N windows (default: 10)
- `--output FILE` - Custom output JSON file path (optional)

## Configuration

The system uses configurable parameters in `config.py`:

### Motion Detection Settings
```python
MOTION_THRESHOLD = 1                    # Motion sensitivity (lower = more sensitive) - optimized for high detection
```

### Analysis Window Settings  
```python
FRAMES_PER_SECOND = 8                   # Frame extraction rate (8 FPS)
ANALYSIS_WINDOW_SECONDS = 2             # Analysis window duration (2 seconds)
```

### Motion Grouping Settings
```python
MOTION_GAP_THRESHOLD = 0.3              # Merge motion events within 0.3s
MINIMUM_MOTION_DENSITY = 0.125          # Require 12.5% motion within windows (0.25s out of 2s) - optimized for high sensitivity
```

### High-Motion Detection Settings
```python
HIGH_MOTION_THRESHOLD = 12.0            # Motion events per second to trigger splitting
HIGH_MOTION_SPLIT_WINDOW_SIZE = 1       # Split high-motion 2s windows into 1s sub-windows
HIGH_MOTION_SPLIT_FPS = 16              # Use 16 FPS for high-motion windows
```

### Motion Enhancement Settings
```python
ENABLE_MOTION_ENHANCEMENT = True        # Apply motion highlighting to frames
MOTION_HIGHLIGHT_THRESHOLD = 12         # Pixel difference threshold (lower = more sensitive)
# Red bounding rectangles are drawn around motion areas (no color overlay configuration needed)
```

## How It Works

### 1. **Motion Detection**
- Scans entire video using frame differencing algorithm
- Configurable sensitivity to avoid false positives
- Progress tracking every 5 seconds

### 2. **Motion Grouping** 
- Groups nearby motion events (within 0.3s) into segments
- Creates timeline-based analysis approach

### 3. **Motion Density Analysis**
- Scans video in 2-second non-overlapping windows  
- Requires minimum motion density (optimized: 12.5% = 0.25s out of 2s)
- Adaptive sampling rate based on motion intensity
- Ensures cost-efficient analysis with no frame duplication

### 4. **High-Motion Detection**
- Automatically detects periods with >12 motion events per second
- Splits high-motion 2s windows into 1s sub-windows with 16 FPS sampling
- Provides enhanced temporal resolution for critical moments

### 5. **Frame Sampling & Enhancement**
- Extracts 8-16 frames at 8 FPS (or 16 FPS for high-motion) from each window
- Applies motion enhancement with red bounding rectangles around moving areas
- Intelligent rectangle merging to avoid overlapping indicators
- Uses frame decimation to select exactly 8 frames for analysis
- Doubled frame resolution (600×450px) for better detail detection

### 6. **Image Composition**
- Creates 1×8 horizontal timeline grids (like comic strips)
- 600×450px frames with clear progression arrows
- Frame numbering and timestamps for temporal understanding
- Timeline headers explaining the sequence format

### 7. **Context Chaining**
- Extracts factual scene descriptions from each analysis (not safety conclusions)
- Passes detailed scene context to subsequent sequences for temporal continuity
- Maintains history of WHO, WHAT, WHERE, and ACTIVITIES across temporal boundaries
- Improves accuracy by providing rich contextual understanding

### 8. **AI Analysis**
- Uses GPT-4.1 (latest 2025 model) with high-detail image processing
- 6.7% improved vision capabilities over GPT-4o
- Horizontal timeline format explicitly explained to LLM
- Red bounding rectangles clearly identified as motion indicators
- Context from previous sequences included for temporal continuity
- Factual scene descriptions requested (not just safety conclusions)
- Robust JSON parsing handles markdown code blocks

### 9. **Results Generation**
- Comprehensive JSON reports with confidence scores
- Detailed descriptions and frame-by-frame analysis
- Saved composite images for debugging

## Output Format

### JSON Structure
```json
{
  "analysis_metadata": {
    "timestamp": "2025-01-15T10:30:00",
    "video_path": "video.mp4",
    "total_sequences_analyzed": 8,
    "violence_incidents_found": 1
  },
  "incidents": [
    {
      "time_range": {
        "start_seconds": 12.5,
        "end_seconds": 16.5,
        "start_formatted": "0:12",
        "end_formatted": "0:16"
      },
      "violence_detected": true,
      "confidence_percentage": 85,
      "description": "Adult appears to be pushing child in frames 3-4",
      "frames_of_concern": [3, 4],
      "composite_image_path": "output/composite_12.50s_to_16.50s.jpg",
      "frames_analyzed": 16
    }
  ],
  "summary": {
    "violence_detected": true,
    "highest_confidence": 85,
    "time_ranges_with_violence": ["0:12-0:16"]
  }
}
```

### Files Created
- `output/analysis_results_TIMESTAMP.json` - Main analysis report
- `output/composite_X.XXs_to_Y.YYs.jpg` - Debug composite images
- `output/` - Directory with all analysis artifacts

## Cost Estimation

**Per 2-second analysis window:**
- Input: ~2,000 tokens (text + 8-frame high-res image)
- Output: ~250 tokens  
- **Cost: ~$0.008 per window**

**Typical 90-second video:**
- ~45 analysis windows (doubled due to 2s windows)
- **Total cost: $0.36** (increased cost for better quality and granularity)

## Troubleshooting

### No Motion Detected
- Lower `MOTION_THRESHOLD` in config.py (try 1-2)
- Check video has actual movement

### Too Few Analysis Windows  
- Lower `MINIMUM_MOTION_DENSITY` (current: 0.125 = 12.5%, try 0.05 = 5%)
- Increase `MOTION_GAP_THRESHOLD` (try 0.5s)
- Remove or increase `--max-sequences` parameter to process more windows

### API Errors
- Verify OpenAI API key is valid
- Check account has sufficient credits
- Ensure video file is accessible

### Performance Issues
- Reduce `--max-sequences` for testing
- Use shorter test videos initially

## Technical Details

- **Video Formats**: Supports MP4, AVI, and other OpenCV-compatible formats
- **Image Processing**: Uses OpenCV for video handling and PIL for composition
- **AI Model**: GPT-4.1 (2025) with enhanced vision processing and motion detection guidance
- **Memory Efficient**: Processes videos in chunks without loading entire video
- **Error Handling**: Comprehensive fallback systems and error recovery