# Rich-Pixel Video Converter - Complete Implementation Plan

## Overview
A Python package that converts and plays videos in the terminal using Unicode half-block characters (▄), leveraging the rich-pixels library for high-quality terminal rendering.

## Project Architecture

### Core Modules

#### 1. Video Processor Module (`video_processor.py`)
**Purpose:** Handle all video input/output operations

**Features:**
- Extract frames from video using ffmpeg-python
- Support for multiple video formats (mp4, avi, mov, mkv, webm)
- Configurable frame extraction:
  - Specific frame rate (e.g., extract at 15 fps from 60 fps video)
  - Frame range selection (start/end timestamps)
  - Every Nth frame extraction
- Memory-efficient streaming (pipe frames directly from ffmpeg)
- Video metadata extraction (resolution, fps, duration, codec info)
- Batch processing for multiple videos

**Key Functions:**
```python
- extract_frames(video_path, fps=None, start_time=0, end_time=None)
- get_video_info(video_path)
- stream_frames(video_path, target_fps=15)
```

#### 2. Frame Converter Module (`frame_converter.py`)
**Purpose:** Convert PIL images to rich-pixel format

**Features:**
- Integration with rich-pixels library
- Multiple rendering modes:
  - HalfcellRenderer (default, uses ▄ character)
  - FullcellRenderer (uses double-width spaces)
  - Custom character mapping support
- Automatic terminal size detection and scaling
- Advanced resize algorithms:
  - Lanczos (high quality)
  - Nearest neighbor (fast, pixelated)
  - Adaptive (based on content)
- Color optimization:
  - Dithering options (Floyd-Steinberg, ordered)
  - Color palette reduction for better terminal compatibility
  - True color (24-bit) vs 256-color mode detection
- Image enhancement:
  - Contrast adjustment for terminal display
  - Brightness normalization
  - Edge enhancement for better character definition

**Key Functions:**
```python
- convert_frame(image, renderer_type='halfcell', width=None, height=None)
- optimize_for_terminal(image, terminal_colors=256)
- auto_scale_to_terminal(image, term_width, term_height)
```

#### 3. Terminal Player Module (`terminal_player.py`)
**Purpose:** Real-time video playback in terminal

**Features:**
- Smooth playback using Rich's Live display
- Frame rate control and synchronization:
  - Adaptive FPS based on conversion speed
  - Frame dropping for maintaining sync
  - Buffering for smooth playback
- Playback controls:
  - Play/Pause (spacebar)
  - Seek forward/backward (arrow keys)
  - Speed adjustment (1-9 keys)
  - Frame stepping (. and ,)
- Terminal handling:
  - Resize detection and re-scaling
  - Alternate screen mode
  - Cursor hiding during playback
- Progress display:
  - Time elapsed/remaining
  - Current frame number
  - Playback speed indicator
- Audio sync (future enhancement)

**Key Functions:**
```python
- play_video(video_path, fps=None, loop=False)
- handle_keyboard_input()
- sync_frame_timing(target_fps, actual_fps)
```

#### 4. Export Module (`exporter.py`)
**Purpose:** Export rich-pixel content to various formats

**Features:**

**Video Export:**
- Render rich-pixel frames back to regular video
- Use matplotlib or PIL to render text as images
- Support various codecs (h264, h265, vp9)
- Configurable quality/bitrate
- Add audio track from original video

**HTML Export:**
- Self-contained HTML file with embedded JavaScript
- CSS-based rendering of rich-pixel characters
- Playback controls in browser
- Responsive design
- Option to embed or link video data

**Frame Export:**
- Save individual frames as:
  - Text files with ANSI codes
  - PNG images of rendered rich-pixels
  - JSON with color/character data
- Batch export with naming patterns

**GIF Export:**
- Animated GIF creation from rich-pixel frames
- Optimized palette generation
- Configurable frame rate and loop settings
- Size optimization

**Key Functions:**
```python
- export_to_video(frames, output_path, fps=15, codec='h264')
- export_to_html(frames, output_path, embed_data=True)
- export_frames(frames, output_dir, format='txt')
- export_to_gif(frames, output_path, fps=10, optimize=True)
```

#### 5. CLI Interface (`cli.py`)
**Purpose:** Command-line interface for all functionality

**Commands:**
```bash
# Play video in terminal
richpixelvid play video.mp4 [options]
  --fps FPS             Target playback FPS
  --width WIDTH         Terminal width in characters
  --height HEIGHT       Terminal height in characters
  --renderer TYPE       Renderer type (halfcell/fullcell)
  --loop               Loop playback

# Convert video to various formats
richpixelvid convert video.mp4 [options]
  --output PATH        Output file path
  --format FORMAT      Output format (video/html/gif/frames)
  --fps FPS           Target FPS for conversion
  --quality QUALITY   Output quality (low/medium/high)

# Preview specific frame
richpixelvid preview video.mp4 [options]
  --frame NUMBER      Frame number to preview
  --time SECONDS      Time position to preview

# Batch processing
richpixelvid batch [videos...] [options]
  --output-dir DIR    Output directory
  --format FORMAT     Output format
  --parallel         Process videos in parallel

# Get video information
richpixelvid info video.mp4
```

### Performance Optimizations

#### 1. Parallel Processing
- Use multiprocessing.Pool for batch conversions
- Parallel frame extraction and conversion pipeline
- Configurable worker count based on CPU cores

#### 2. Memory Management
- Stream processing (never load entire video to memory)
- Frame buffer with configurable size
- Garbage collection optimization
- Memory-mapped file support for large videos

#### 3. Caching System
- LRU cache for converted frames
- Disk cache for repeated playbacks
- Persistent cache with size limits
- Cache warming for smooth playback

#### 4. Adaptive Quality
- Dynamic resolution based on:
  - Terminal size
  - System performance
  - Video content complexity
- Automatic quality degradation to maintain FPS
- User-configurable quality presets

### Advanced Features

#### 1. Filters and Effects
- ASCII art filters (different character sets)
- Color filters (sepia, grayscale, etc.)
- Motion blur simulation
- Edge detection mode
- Custom shader-like effects

#### 2. Streaming Support
- YouTube video playback (via youtube-dl)
- RTMP/HLS stream support
- Webcam input
- Screen recording playback

#### 3. Interactive Mode
- Video editing capabilities:
  - Trim/cut sections
  - Apply filters
  - Adjust colors
- Frame-by-frame annotation
- Export selected portions

#### 4. Network Features
- Stream rich-pixel video over network
- Web server mode for browser viewing
- Telnet/SSH server for remote viewing
- Multi-user synchronized playback

### Testing Strategy

#### Unit Tests
- Frame extraction accuracy
- Color conversion correctness
- Resize algorithm validation
- Terminal size detection
- Frame timing accuracy

#### Integration Tests
- End-to-end video playback
- Export format validation
- CLI command testing
- Performance benchmarks

#### Test Videos
- Various resolutions (480p to 4K)
- Different frame rates (24, 30, 60 fps)
- Multiple codecs (h264, h265, vp9)
- Edge cases (very short, very long, corrupted)

### Documentation

#### User Documentation
- Installation guide
- Quick start tutorial
- Command reference
- Configuration options
- Troubleshooting guide

#### Developer Documentation
- API reference
- Architecture overview
- Contributing guidelines
- Plugin development guide

### Dependencies

#### Core Dependencies
```
rich-pixels      # Rich-pixel rendering
rich            # Terminal UI framework
pillow          # Image processing
ffmpeg-python   # Video processing
click           # CLI framework
numpy           # Numerical operations
```

#### Optional Dependencies
```
matplotlib      # Advanced rendering
imageio        # Alternative video I/O
colorama       # Windows color support
pyyaml         # Configuration files
requests       # Network features
youtube-dl     # YouTube support
```

### Platform Support

#### Linux
- Full feature support
- Optimal performance
- Native terminal capabilities

#### macOS
- Full feature support
- Terminal.app and iTerm2 optimization
- Metal acceleration (future)

#### Windows
- Colorama for ANSI support
- Windows Terminal optimization
- PowerShell integration

### Future Enhancements

1. **Audio Support**
   - Synchronized audio playback
   - Audio visualization mode
   - Subtitle rendering

2. **AI Integration**
   - Content-aware scaling
   - Scene detection
   - Automatic quality optimization

3. **Hardware Acceleration**
   - GPU-based frame conversion
   - SIMD optimizations
   - Hardware video decoding

4. **Plugin System**
   - Custom renderers
   - Effect plugins
   - Export format plugins

5. **Mobile Support**
   - Termux compatibility
   - iOS/Android terminal apps
   - Touch controls

## Project Timeline

### Phase 1: MVP (Current)
- [x] Basic video playback
- [x] Simple CLI interface
- [x] Core frame conversion

### Phase 2: Enhancement
- [ ] Export capabilities
- [ ] Performance optimizations
- [ ] Advanced playback controls

### Phase 3: Advanced Features
- [ ] Streaming support
- [ ] Network features
- [ ] Plugin system

### Phase 4: Polish
- [ ] Comprehensive testing
- [ ] Documentation
- [ ] Platform optimization

## Configuration File Example

```yaml
# .richpixelvid.yml
player:
  default_fps: 15
  renderer: halfcell
  auto_scale: true
  buffer_size: 30

export:
  video_codec: h264
  quality: high
  default_format: html

cache:
  enabled: true
  max_size: 1GB
  location: ~/.cache/richpixelvid

terminal:
  colors: 256
  unicode: true
  clear_screen: true
```

## Contributing Guidelines

1. Fork the repository
2. Create feature branch
3. Write tests for new features
4. Ensure all tests pass
5. Update documentation
6. Submit pull request

## License
MIT License - See LICENSE file for details