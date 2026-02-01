import os
import sys
from dotenv import load_dotenv

load_dotenv()

from app.config import Config
from app.audio.recorder import AudioRecorder
from app.asr.whisper_asr import WhisperASR
from app.llm.flan import FlanClient
from app.memory.store import ConversationStore
from app.memory.threads import ThreadInferencer
from app.agents.agent import Agent
from app.agents.orchestrator import Orchestrator
from app.utils.similarity import SimilarityChecker


def is_trivial(text: str) -> bool:
    if not text:
        return True
    cleaned = text.strip().lower()
    if len(cleaned) < 3:
        return True
    trivial_phrases = {"", "um", "uh", "hmm", "hm", "ah", "oh", "okay", "ok"}
    if cleaned in trivial_phrases:
        return True
    return False


def main():
    print("🔧 DEBUG MODE - Initializing Adaptive Multi-Agent Response Engine...")

    config = Config()
    print(f"🎤 Silence threshold: {config.silence_threshold}")
    print(f"⏱️ Silence duration: {config.silence_duration}")

    print(f"🎧 Loading Whisper ASR ({config.whisper_model})...")
    asr = WhisperASR(config)

    print(f"🤖 Loading LLM...")
    from app.llm.llm_manager import LLMManager
    llm_manager = LLMManager(config)
    print(f"✓ Using {llm_manager.get_client_name()} for question generation")

    memory = ConversationStore(similarity_window=config.similarity_window)
    thread_inferencer = ThreadInferencer(
        update_interval=config.thread_update_interval
    )
    similarity_checker = SimilarityChecker(threshold=config.similarity_threshold)

    actual_num_agents = 1 if config.single_person_mode else config.num_agents
    
    agents = []
    for i in range(actual_num_agents):
        if config.single_person_mode:
            agent_name = "Interviewer"
        else:
            agent_name = f"Interviewer_{i + 1}"
        agent = Agent(name=agent_name, flan_client=llm_manager)
        agents.append(agent)

    orchestrator = Orchestrator(
        agents=agents,
        flan_client=llm_manager,
        memory=memory,
        thread_inferencer=thread_inferencer,
        similarity_checker=similarity_checker,
        config=config
    )

    print("🎤 Initializing audio recorder...")
    recorder = AudioRecorder(config)

    print("\n" + "=" * 50)
    if config.single_person_mode:
        print("🔧 DEBUG - SINGLE PERSON INTERVIEW MODE")
        print("=" * 50)
        print("One interviewer will interact with you.")
    else:
        print("🔧 DEBUG - INTERVIEW TRAINING SIMULATION")
        print("=" * 50)
        print("You are the INTERVIEWEE. Speak about your concerns.")
        print("Interviewers will ask questions to learn.")
    print("Press Ctrl+C to exit.")
    print("=" * 50 + "\n")

    # Start with opening question and generate video
    opening_question = orchestrator.start_interview()
    if opening_question:
        print(f"[INTERVIEWER]: {opening_question}")
        orchestrator.generate_opening_video(opening_question, "Interviewer")
        print()

    try:
        while True:
            print("🎤 Listening for audio...")
            wav_path = recorder.record_utterance()
            
            if not wav_path:
                print("❌ No audio recorded")
                continue
                
            print(f"✅ Audio recorded: {wav_path}")
            
            try:
                print("🎧 Transcribing audio...")
                transcript, detected_language = asr.transcribe(wav_path)
                print(f"📝 Raw transcript: '{transcript}'")
                print(f"🌍 Detected language: {detected_language}")
                
            except Exception as e:
                print(f"❌ Transcription error: {e}")
                continue
            finally:
                if os.path.exists(wav_path):
                    os.remove(wav_path)
                    print("🗑️ Cleaned up audio file")
            
            if is_trivial(transcript):
                print(f"⚠️ Transcript marked as trivial: '{transcript}'")
                continue
                
            print(f"✅ [INTERVIEWEE]: {transcript}")
            print("🤖 Generating response...")
            
            try:
                orchestrator.run_interaction(transcript, detected_language)
            except Exception as e:
                print(f"❌ Response generation error: {e}")
                
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down...")
        # Run Wav2Lip batch processing on all generated WAV files
        print("🎬 Starting Wav2Lip batch processing...")
        orchestrator.run_wav2lip_batch()
    finally:
        recorder.cleanup()
        print("👋 Goodbye.")
        sys.exit(0)


if __name__ == "__main__":
    main()