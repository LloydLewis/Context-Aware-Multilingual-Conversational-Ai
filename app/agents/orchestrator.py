from typing import List, Optional, Tuple
from app.agents.agent import Agent
from app.llm.flan import FlanClient
from app.llm.prompts import INTENT_CLASSIFICATION_PROMPT
from app.memory.store import ConversationStore
from app.memory.threads import ThreadInferencer
from app.utils.similarity import SimilarityChecker
from app.config import Config
from app.tts.elevenlabs_service import ElevenLabsTTSService
from app.tts.audio_player import AudioPlayer
from app.video.wav2lip_service import Wav2LipVideoService
import logging
import subprocess
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


class Orchestrator:
    def __init__(
        self,
        agents: List[Agent],
        flan_client: FlanClient,
        memory: ConversationStore,
        thread_inferencer: ThreadInferencer,
        similarity_checker: SimilarityChecker,
        config: Config
    ):
        self.agents = agents
        self.flan_client = flan_client
        self.memory = memory
        self.thread_inferencer = thread_inferencer
        self.similarity_checker = similarity_checker
        self.config = config
        self.round_robin_index = 0
        self.tts_service: Optional[ElevenLabsTTSService] = None
        self.audio_player: Optional[AudioPlayer] = None
        self.video_service: Optional[Wav2LipVideoService] = None
        self.agent_voice_map = {}
        self.detected_language = "English"
        self.mode = "interview" if config.interview_mode else "interview"
        
        if not self.config.single_person_mode:
            for i, agent in enumerate(agents):
                voice_index = i % len(self.config.interviewer_voices)
                self.agent_voice_map[agent.name] = self.config.interviewer_voices[voice_index]
        
        if self.config.enable_tts:
            if self.config.elevenlabs_api_key:
                try:
                    self.tts_service = ElevenLabsTTSService(
                        api_key=self.config.elevenlabs_api_key,
                        voice_id=self.config.elevenlabs_voice_id,
                        timeout=self.config.tts_timeout,
                        tts_enabled=self.config.enable_tts
                    )
                    self.audio_player = AudioPlayer()
                    
                    # Initialize video service for real-time lip sync if enabled
                    if self.config.enable_realtime_video:
                        self.video_service = Wav2LipVideoService(config)
                        logger.info("TTS and Real-time Video services initialized successfully")
                    else:
                        logger.info("TTS service initialized successfully (video disabled)")
                except Exception as e:
                    logger.error(f"Failed to initialize TTS/Video services: {e}")
                    self.tts_service = None
                    self.audio_player = None
                    self.video_service = None
            else:
                logger.warning("TTS enabled but ELEVENLABS_API_KEY not configured - TTS disabled")

    def classify_intent(self, text: str) -> str:
        prompt = INTENT_CLASSIFICATION_PROMPT.format(text=text)
        response = self.flan_client.generate(prompt, max_new_tokens=16, temperature=0.1)
        intent = response.strip().upper()

        valid_intents = [
            "INFORMATION", "EMOTIONAL_EXPRESSION", "REQUEST_REPEAT",
            "REQUEST_CLARIFICATION", "DEFENSIVE", "ELABORATION", "QUESTION"
        ]

        for valid in valid_intents:
            if valid in intent:
                return valid

        return "INFORMATION"

    def select_speaking_agent(self, context: str, intent: str) -> Agent:
        last_agent_name = self.memory.last_agent
        if last_agent_name:
            for agent in self.agents:
                if agent.name == last_agent_name:
                    import random
                    if random.random() < 0.5:
                        return agent
        
        selected = self.agents[self.round_robin_index]
        self.round_robin_index = (self.round_robin_index + 1) % len(self.agents)
        return selected

    def check_and_regenerate(
        self,
        agent: Agent,
        response: str,
        context: str,
        intent: str,
        strategy: str,
        language: str
    ) -> str:
        recent_outputs = self.memory.get_recent_agent_outputs()

        if self.similarity_checker.is_too_similar(response, recent_outputs):
            for attempt in range(2):
                new_response = agent.generate_response(context, intent, strategy, language)
                if not self.similarity_checker.is_too_similar(new_response, recent_outputs):
                    return new_response
            return new_response

        return response

    def process_turn(self, primary_text: str, detected_language: str = "English") -> Tuple[str, str, str]:
        self.detected_language = detected_language
        
        if self.mode == "interview":
            return self._process_interview_turn(primary_text, detected_language)
        else:
            return self._process_interview_turn_alt(primary_text, detected_language)

    def _process_interview_turn(self, primary_text: str, detected_language: str = "English") -> Tuple[str, str, str]:
        """Process turn for interview mode"""
        # In interview mode, we don't use intent classification
        intent = "INFORMATION"
        
        self.memory.add_primary_turn(primary_text, intent)
        self.thread_inferencer.update_if_needed(self.memory)
        context = self.memory.build_context(self.config.max_context_turns)
        
        # In interview mode, typically use the first agent (interviewer)
        selected_agent = self.agents[0] if self.agents else None
        if not selected_agent:
            raise ValueError("No agents available for interview")
        
        strategy = "INTERVIEW_QUESTION"  # Interview-specific strategy
        response = selected_agent.generate_response(context, language=detected_language)
        
        # Check for similarity and regenerate if needed
        response = self.check_and_regenerate(selected_agent, response, context, intent, strategy, detected_language)
        
        self.memory.add_agent_turn(selected_agent.name, response, strategy)
        return selected_agent.name, strategy, response

    def _process_interview_turn_alt(self, primary_text: str, detected_language: str = "English") -> Tuple[str, str, str]:
        """Process turn for interview mode (original functionality)"""
        if self.config.use_intent_classification:
            intent = self.classify_intent(primary_text)
        else:
            intent = "INFORMATION"
        
        self.memory.add_primary_turn(primary_text, intent)
        self.thread_inferencer.update_if_needed(self.memory)
        context = self.memory.build_context(self.config.max_context_turns)
        selected_agent = self.select_speaking_agent(context, intent)
        strategy = selected_agent.select_strategy(context, intent)
        response = selected_agent.generate_response(context, intent, strategy, detected_language)
        response = self.check_and_regenerate(selected_agent, response, context, intent, strategy, detected_language)
        self.memory.add_agent_turn(selected_agent.name, response, strategy)
        return selected_agent.name, strategy, response

    def start_interview(self) -> str:
        """Start the interview with an opening question"""
        if not self.agents:
            return "Tell me about yourself and your background."
        
        interviewer = self.agents[0]
        
        # Try to get opening question from agent (for interview mode)
        if self.mode == "interview":
            opening_question = interviewer.get_opening_question()
            if opening_question:
                self.memory.add_agent_turn(interviewer.name, opening_question, "OPENING_QUESTION")
                return opening_question
        
        # Default opening question for non-interview mode
        from app.llm.prompts import INTERVIEW_TOPICS
        default_question = INTERVIEW_TOPICS[0]["questions"][0]
        self.memory.add_agent_turn(interviewer.name, default_question, "OPENING_QUESTION")
        return default_question

    def generate_opening_video(self, question: str, agent_name: str = "Interviewer") -> None:
        """Generate video for the opening question"""
        if not self.tts_service:
            return
        
        try:
            voice_id = None
            if not self.config.single_person_mode and agent_name in self.agent_voice_map:
                voice_id = self.agent_voice_map[agent_name]
            
            if self.video_service and self.config.enable_realtime_video:
                # Generate audio data
                print("🎬 Generating opening video...", end="", flush=True)
                audio_data = self.tts_service.text_to_speech(question, voice_id=voice_id, language=self.detected_language)
                print("\r" + " " * 40 + "\r", end="", flush=True)
                
                if audio_data:
                    # Create lip-synced video
                    print("🎥 Creating video...", end="", flush=True)
                    video_path = self.video_service.create_video_from_audio(audio_data, question)
                    print("\r" + " " * 20 + "\r", end="", flush=True)
                    
                    if video_path:
                        # Display the video
                        self.video_service.display_video(video_path)
                        
                        # Clean up old videos to save space
                        self.video_service.cleanup_old_videos(max_videos=5)
                    else:
                        print("❌ Video generation failed")
                else:
                    print("❌ Audio generation failed")
            
            elif self.audio_player:
                # Audio-only mode
                print("Generating audio...", end="", flush=True)
                audio_data = self.tts_service.text_to_speech(question, voice_id=voice_id, language=self.detected_language)
                print("\r" + " " * 20 + "\r", end="", flush=True)
                if audio_data:
                    self.audio_player.play_audio(audio_data)
                    
        except Exception as e:
            logger.error(f"Error generating opening video: {e}")
            print(f"❌ Error: {e}")

    def run_interaction(self, primary_text: str, detected_language: str = "English") -> None:
        try:
            print("Processing...", end="", flush=True)
            agent_name, strategy, response = self.process_turn(primary_text, detected_language)
            print("\r" + " " * 20 + "\r", end="", flush=True)
            
            # Display name based on mode
            if self.mode == "interview":
                if agent_name == "Interviewer" or "interviewer" in agent_name.lower():
                    display_name = "INTERVIEWER"
                else:
                    display_name = "INTERVIEWER"
            else:
                # Interview mode display names
                if agent_name == "Interviewer":
                    display_name = "INTERVIEWER"
                else:
                    interviewer_num = agent_name.split("_")[-1] if "_" in agent_name else "1"
                    display_name = f"INTERVIEWER {interviewer_num}"
            
            if not response or len(response.strip()) < 3:
                response = "Can you tell me more about that?"
            
            # Generate and display video immediately if enabled, otherwise just play audio
            if self.tts_service:
                try:
                    voice_id = None
                    if not self.config.single_person_mode and agent_name in self.agent_voice_map:
                        voice_id = self.agent_voice_map[agent_name]
                    
                    if self.video_service and self.config.enable_realtime_video:
                        # Real-time video generation mode
                        print("🎬 Generating lip-synced video...", end="", flush=True)
                        
                        # Generate audio data
                        audio_data = self.tts_service.text_to_speech(response, voice_id=voice_id, language=detected_language)
                        print("\r" + " " * 40 + "\r", end="", flush=True)
                        
                        if audio_data:
                            # Create lip-synced video immediately
                            print("🎥 Creating video...", end="", flush=True)
                            video_path = self.video_service.create_video_from_audio(audio_data, response)
                            print("\r" + " " * 20 + "\r", end="", flush=True)
                            
                            if video_path:
                                # Display the video
                                self.video_service.display_video(video_path)
                                
                                # Clean up old videos to save space
                                self.video_service.cleanup_old_videos(max_videos=5)
                                
                                print(f"[{display_name}]: {response}\n")
                            else:
                                print(f"[{display_name}]: {response}")
                                print("❌ Video generation failed\n")
                        else:
                            print(f"[{display_name}]: {response}")
                            print("❌ Audio generation failed\n")
                    
                    elif self.audio_player:
                        # Traditional audio-only mode
                        print("Generating audio...", end="", flush=True)
                        
                        audio_data = self.tts_service.text_to_speech(response, voice_id=voice_id, language=detected_language)
                        print("\r" + " " * 20 + "\r", end="", flush=True)
                        if audio_data:
                            self.audio_player.play_audio(audio_data)
                        
                        print(f"[{display_name}]: {response}\n")
                    
                    else:
                        # Text-only fallback
                        print(f"[{display_name}]: {response}\n")
                        
                except Exception as e:
                    print("\r" + " " * 40 + "\r", end="", flush=True)
                    logger.error(f"TTS/VIDEO_ERROR [RUNTIME]: Error during processing: {e}")
                    print(f"[{display_name}]: {response}")
                    print(f"❌ Processing error: {e}\n")
            else:
                # No TTS service available
                print(f"[{display_name}]: {response}\n")
                
        except Exception as e:
            print(f"\n⚠ Error generating response: {e}")
            print("Trying again...\n")


