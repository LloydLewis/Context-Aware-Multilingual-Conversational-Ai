import logging
from typing import Optional
from elevenlabs import ElevenLabs
import os
from datetime import datetime
from pydub import AudioSegment
import glob


logger = logging.getLogger(__name__)


class ElevenLabsTTSService:
    def __init__(
        self,
        api_key: str,
        voice_id: str = "iP95p4xoKVk53GoZ742B",
        timeout: int = 30,
        tts_enabled: bool = True
    ):
        self.api_key = api_key
        self.voice_id = voice_id
        self.timeout = timeout
        self.tts_enabled = tts_enabled
        self.client = ElevenLabs(api_key=api_key)
        
        # Use the specified output directory structure
        self.base_dir = r"C:\Users\lloyd\vr360_lipsyncoverlay\Assets\StreamingAssets\Generated"
        self.incoming_dir = os.path.join(self.base_dir, "incoming")
        self.output_dir = os.path.join(self.base_dir, "output")
        
        # Create directories
        os.makedirs(self.incoming_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)

    def get_next_question_number(self) -> int:
        """Get the next chronological number for question files (0-999)"""
        existing_files = glob.glob(os.path.join(self.incoming_dir, "question_*.wav"))
        if not existing_files:
            return 0
        
        # Extract numbers from existing files
        numbers = []
        for file_path in existing_files:
            filename = os.path.basename(file_path)
            try:
                # Extract number from "question_XXX.wav"
                number_str = filename.replace("question_", "").replace(".wav", "")
                number = int(number_str)
                if 0 <= number <= 999:
                    numbers.append(number)
            except ValueError:
                continue
        
        if not numbers:
            return 0
        
        # Find the next available number
        for i in range(1000):
            if i not in numbers:
                return i
        
        # If all numbers 0-999 are used, wrap around to 0
        return 0

    def text_to_speech(self, text: str, voice_id: str = None, language: str = "English", save_to_file: bool = False) -> Optional[bytes]:
        if not self.tts_enabled:
            return None
        
        use_voice = voice_id if voice_id else self.voice_id
        
        if language.lower() == "english" or language.lower() == "en":
            model_id = "eleven_turbo_v2_5"
        else:
            model_id = "eleven_multilingual_v2"
        
        try:
            audio_generator = self.client.text_to_speech.convert(
                voice_id=use_voice,
                text=text,
                model_id=model_id,
                output_format="mp3_44100_128"
            )
            
            audio_data = b"".join(audio_generator)
            
            # Only save to file if explicitly requested (for batch processing)
            if save_to_file:
                # Get next chronological number and create filenames
                question_number = self.get_next_question_number()
                mp3_filename = f"question_{question_number:03d}.mp3"
                wav_filename = f"question_{question_number:03d}.wav"
                mp3_filepath = os.path.join(self.incoming_dir, mp3_filename)
                wav_filepath = os.path.join(self.incoming_dir, wav_filename)
                
                # Save MP3 data directly
                with open(mp3_filepath, 'wb') as mp3_file:
                    mp3_file.write(audio_data)
                
                # Convert MP3 to WAV using pydub
                try:
                    # Load the MP3 file and convert to WAV
                    sound = AudioSegment.from_mp3(mp3_filepath)
                    sound.export(wav_filepath, format="wav")
                    logger.info(f"Successfully converted {mp3_filepath} to {wav_filepath}")
                    
                    # Delete the MP3 file after successful conversion
                    os.remove(mp3_filepath)
                    logger.info(f"Deleted MP3 file: {mp3_filepath}")
                    
                except Exception as e:
                    logger.error(f"An error occurred during MP3 to WAV conversion: {e}")
                    logger.error("Please ensure FFmpeg is installed and accessible in your system's PATH.")
                
                logger.info(f"Saved TTS audio to {wav_filepath}")
            
            return audio_data
            
        except Exception as e:
            logger.error(f"ElevenLabs TTS error: {e}")
            return None





