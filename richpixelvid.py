#!/usr/bin/env python3
"""
Rich-Pixel Video Player - Play videos in terminal using Unicode half-block characters
"""

import time
import subprocess
from pathlib import Path
from typing import Optional, Iterator
import click
import numpy as np
from PIL import Image
from rich.console import Console
from rich.live import Live
from rich_pixels import Pixels
from rich_pixels._renderer import HalfcellRenderer


class VideoPlayer:
    """Handles video playback in rich-pixel format"""
    
    def __init__(self, console: Console):
        self.console = console
        self.renderer = HalfcellRenderer()
        self.frame_count = 0
        self.start_time = None
        
    def get_video_info(self, video_path: str) -> dict:
        """Get video metadata using ffprobe"""
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-select_streams', 'v:0',
            '-count_packets',
            '-show_entries', 'stream=width,height,r_frame_rate,duration,nb_frames',
            '-of', 'csv=p=0',
            video_path
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            parts = result.stdout.strip().split(',')
            
            # Parse frame rate (might be in format like "30/1" or "25")
            fps_str = parts[2] if len(parts) > 2 else "30"
            if '/' in fps_str:
                num, den = fps_str.split('/')
                fps = float(num) / float(den)
            else:
                fps = float(fps_str) if fps_str else 30.0
                
            return {
                'width': int(parts[0]) if len(parts) > 0 and parts[0] else 1920,
                'height': int(parts[1]) if len(parts) > 1 and parts[1] else 1080,
                'fps': fps,
                'duration': float(parts[3]) if len(parts) > 3 and parts[3] else 0,
                'total_frames': int(parts[4]) if len(parts) > 4 and parts[4] else 0
            }
        except (subprocess.CalledProcessError, ValueError, IndexError) as e:
            # Fallback to defaults if ffprobe fails
            return {
                'width': 1920,
                'height': 1080,
                'fps': 30.0,
                'duration': 0,
                'total_frames': 0
            }
    
    def extract_frames(self, video_path: str, target_fps: float = 15, 
                      target_width: Optional[int] = None, 
                      target_height: Optional[int] = None) -> Iterator[Image.Image]:
        """Extract frames from video using ffmpeg pipe"""
        
        # Calculate terminal-appropriate dimensions
        term_width, term_height = self.console.size
        
        # Account for half-cell rendering (each character = 2 vertical pixels)
        # Leave some margin for UI elements
        max_width = term_width - 4
        max_height = (term_height - 6) * 2  # *2 because halfcell uses 2 pixels per row
        
        # Get video info
        info = self.get_video_info(video_path)
        video_width = info['width']
        video_height = info['height']
        
        # Calculate scaling to fit terminal
        if target_width is None or target_height is None:
            # Calculate aspect-preserving dimensions
            aspect_ratio = video_width / video_height
            
            # Try to fit width first
            new_width = min(max_width, video_width)
            new_height = int(new_width / aspect_ratio)
            
            # If height is too large, fit by height instead
            if new_height > max_height:
                new_height = max_height
                new_width = int(new_height * aspect_ratio)
            
            # Ensure even height for halfcell renderer
            if new_height % 2 != 0:
                new_height += 1
                
            target_width = new_width
            target_height = new_height
        
        # Build ffmpeg command
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-vf', f'fps={target_fps},scale={target_width}:{target_height}',
            '-f', 'rawvideo',
            '-pix_fmt', 'rgb24',
            '-'
        ]
        
        # Start ffmpeg process
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        
        frame_size = target_width * target_height * 3  # 3 bytes per pixel (RGB)
        
        try:
            while True:
                # Read frame data
                frame_data = process.stdout.read(frame_size)
                if len(frame_data) != frame_size:
                    break
                    
                # Convert to numpy array and then to PIL Image
                frame_array = np.frombuffer(frame_data, dtype=np.uint8)
                frame_array = frame_array.reshape((target_height, target_width, 3))
                
                # Convert to PIL Image
                image = Image.fromarray(frame_array, mode='RGB')
                yield image
                
        finally:
            process.terminate()
            process.wait()
    
    def play(self, video_path: str, fps: Optional[float] = None, loop: bool = False):
        """Play video in terminal"""
        
        if not Path(video_path).exists():
            self.console.print(f"[red]Error: Video file '{video_path}' not found[/red]")
            return
            
        # Get video info
        info = self.get_video_info(video_path)
        
        # Use target FPS if specified, otherwise use a reasonable default
        if fps is None:
            # Use lower FPS for terminal display (15 fps is usually smooth enough)
            fps = min(15, info['fps'])
        
        frame_duration = 1.0 / fps
        
        self.console.print(f"[cyan]Loading video: {Path(video_path).name}[/cyan]")
        self.console.print(f"[dim]Resolution: {info['width']}x{info['height']} @ {info['fps']:.1f} fps[/dim]")
        self.console.print(f"[dim]Playing at: {fps:.1f} fps[/dim]")
        self.console.print("[dim]Press Ctrl+C to stop[/dim]\n")
        
        try:
            while True:  # Loop for video replay if requested
                # Create frame iterator
                frames = self.extract_frames(video_path, target_fps=fps)
                
                # Play frames
                with Live(console=self.console, refresh_per_second=fps * 2, transient=True) as live:
                    self.start_time = time.time()
                    self.frame_count = 0
                    
                    for frame in frames:
                        frame_start = time.time()
                        
                        # Convert frame to rich-pixels
                        pixels = Pixels.from_image(frame, renderer=self.renderer)
                        
                        # Update display directly with pixels
                        live.update(pixels)
                        
                        # Frame timing
                        self.frame_count += 1
                        elapsed = time.time() - frame_start
                        sleep_time = frame_duration - elapsed
                        
                        if sleep_time > 0:
                            time.sleep(sleep_time)
                    
                    if not loop:
                        break
                        
                    # Show replay message
                    if loop:
                        self.console.print("\n[dim]Replaying...[/dim]")
                        time.sleep(0.5)
                        
        except KeyboardInterrupt:
            self.console.print("\n[yellow]Playback stopped[/yellow]")
        except Exception as e:
            self.console.print(f"\n[red]Error during playback: {e}[/red]")


@click.command()
@click.argument('video_path', type=click.Path(exists=True))
@click.option('--fps', type=float, help='Playback frame rate (default: auto)')
@click.option('--loop', is_flag=True, help='Loop video playback')
@click.option('--width', type=int, help='Video width in characters')
@click.option('--height', type=int, help='Video height in characters (will be doubled for halfcell)')
def main(video_path: str, fps: Optional[float], loop: bool, 
         width: Optional[int], height: Optional[int]):
    """Play video in terminal using rich-pixel format"""
    
    console = Console()
    player = VideoPlayer(console)
    
    # Clear screen for better experience
    console.clear()
    
    player.play(video_path, fps=fps, loop=loop)


if __name__ == '__main__':
    main()