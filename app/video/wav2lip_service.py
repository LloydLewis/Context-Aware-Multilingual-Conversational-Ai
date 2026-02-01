import logging
import subprocess
import os
import tempfile
from pathlib import Path
from typing import Optional
import time

logger = logging.getLogger(__name__)


class Wav2LipVideoService:
    def __init__(self, config):
        self.config = config
        
        # Wav2Lip configuration
        self.wav2lip_dir = Path(r"C:\Users\lloyd\Wav2Lip")
        self.venv_python = self.wav2lip_dir / ".venv" / "Scripts" / "python.exe"
        self.face_video = r"C:\Users\lloyd\vr360_lipsyncoverlay\final_capture.mp4"
        
        # Output directory for immediate videos
        self.output_dir = Path(r"C:\Users\lloyd\vr360_lipsyncoverlay\Assets\StreamingAssets\Generated\realtime")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Check if virtual environment exists
        if not self.venv_python.exists():
            logger.warning("Wav2Lip virtual environment not found, using system python")
            self.venv_python = "python"
        
        # Verify face video exists
        if not os.path.exists(self.face_video):
            logger.error(f"Face video not found: {self.face_video}")
            raise FileNotFoundError(f"Face video not found: {self.face_video}")
    
    def create_video_from_audio(self, audio_data: bytes, question_text: str = "") -> Optional[str]:
        """
        Create a lip-synced video immediately from audio data
        Returns the path to the generated video file
        """
        try:
            # Create temporary audio file
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_audio:
                temp_audio.write(audio_data)
                temp_audio_path = temp_audio.name
            
            # Generate unique output filename
            timestamp = int(time.time() * 1000)  # milliseconds for uniqueness
            output_filename = f"response_{timestamp}.mp4"
            output_path = self.output_dir / output_filename
            
            logger.info(f"🎬 Creating lip-synced video: {output_filename}")
            
            # Run Wav2Lip inference
            cmd = [
                str(self.venv_python),
                "inference.py",
                "--checkpoint_path", "checkpoints/wav2lip_gan.pth",
                "--face", self.face_video,
                "--audio", temp_audio_path,
                "--outfile", str(output_path),
                "--pads", "0", "10", "0", "0",
                "--resize_factor", "2",
                "--nosmooth",
                "--static", "True"
            ]
            
            # Run with timeout
            result = subprocess.run(
                cmd, 
                cwd=self.wav2lip_dir, 
                capture_output=True, 
                text=True, 
                timeout=60  # 60 second timeout for real-time processing
            )
            
            # Clean up temporary audio file
            try:
                os.unlink(temp_audio_path)
            except Exception as e:
                logger.warning(f"Failed to clean up temp audio file: {e}")
            
            if result.returncode == 0:
                logger.info(f"✅ Video created successfully: {output_path}")
                return str(output_path)
            else:
                logger.error(f"❌ Wav2Lip failed: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            logger.error("❌ Wav2Lip processing timed out (60s)")
            return None
        except Exception as e:
            logger.error(f"❌ Error creating video: {e}")
            return None
    
    def display_video(self, video_path: str) -> bool:
        """
        Display the generated video using VLC with auto-close when finished
        """
        try:
            if not os.path.exists(video_path):
                logger.error(f"Video file not found: {video_path}")
                return False
            
            logger.info(f"🎥 Displaying video: {os.path.basename(video_path)}")
            
            # Try to use VLC with auto-close options
            vlc_paths = [
                r"C:\Program Files\VideoLAN\VLC\vlc.exe",
                r"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
            ]
            
            vlc_found = False
            for vlc_path in vlc_paths:
                if os.path.exists(vlc_path):
                    # VLC options: play and quit when done, no interface
                    subprocess.Popen([
                        vlc_path,
                        video_path,
                        '--play-and-exit',  # Close when video finishes
                        '--no-video-title-show',  # Don't show filename
                        '--qt-minimal-view',  # Minimal interface
                    ])
                    vlc_found = True
                    break
            
            if not vlc_found:
                # Fallback to Windows Media Player with auto-close
                subprocess.Popen([
                    'wmplayer.exe',
                    video_path,
                    '/play',
                    '/close'
                ])
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error displaying video: {e}")
            return False
    
    def cleanup_old_videos(self, max_videos: int = 10):
        """
        Clean up old video files to prevent disk space issues
        Keep only the most recent videos
        """
        try:
            video_files = list(self.output_dir.glob("response_*.mp4"))
            
            if len(video_files) <= max_videos:
                return
            
            # Sort by creation time (oldest first)
            video_files.sort(key=lambda x: x.stat().st_ctime)
            
            # Remove oldest files
            files_to_remove = video_files[:-max_videos]
            for file_path in files_to_remove:
                try:
                    file_path.unlink()
                    logger.info(f"🗑️ Cleaned up old video: {file_path.name}")
                except Exception as e:
                    logger.warning(f"Failed to remove old video {file_path}: {e}")
                    
        except Exception as e:
            logger.error(f"Error during video cleanup: {e}")