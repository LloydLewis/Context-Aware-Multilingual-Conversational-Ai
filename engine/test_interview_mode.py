#!/usr/bin/env python3
"""
Test script to verify interview mode functionality
"""

import os
import sys
from dotenv import load_dotenv

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

load_dotenv()

from app.config import Config
from app.llm.llm_manager import LLMManager
from app.memory.store import ConversationStore
from app.memory.threads import ThreadInferencer
from app.agents.agent import Agent
from app.agents.orchestrator import Orchestrator
from app.utils.similarity import SimilarityChecker


def test_interview_mode():
    print("Testing Interview Mode Integration...")
    
    # Configure for interview mode
    config = Config()
    config.interview_mode = True
    config.single_person_mode = True
    config.enable_tts = False  # Disable TTS for testing
    
    print(f"✓ Interview mode: {config.interview_mode}")
    print(f"✓ Max exchanges per topic: {config.max_exchanges_per_topic}")
    
    # Initialize LLM
    llm_manager = LLMManager(config)
    print(f"✓ Using {llm_manager.get_client_name()} for question generation")
    
    # Initialize memory with interview mode
    memory = ConversationStore(
        similarity_window=config.similarity_window,
        mode="interview"
    )
    
    thread_inferencer = ThreadInferencer(
        update_interval=config.thread_update_interval
    )
    similarity_checker = SimilarityChecker(threshold=config.similarity_threshold)
    
    # Create interviewer agent
    interviewer = Agent(name="Interviewer", flan_client=llm_manager, mode="interview")
    agents = [interviewer]
    
    print(f"✓ Created interviewer agent in interview mode")
    
    # Test topic progression
    print(f"✓ Current topic: {interviewer.get_current_topic()['topic']}")
    print(f"✓ Next topic: {interviewer.get_next_topic()}")
    print(f"✓ Opening question: {interviewer.get_opening_question()}")
    
    # Initialize orchestrator
    orchestrator = Orchestrator(
        agents=agents,
        flan_client=llm_manager,
        memory=memory,
        thread_inferencer=thread_inferencer,
        similarity_checker=similarity_checker,
        config=config
    )
    
    print(f"✓ Orchestrator mode: {orchestrator.mode}")
    
    # Test interview start
    opening_question = orchestrator.start_interview()
    print(f"✓ Opening question: {opening_question}")
    
    # Test a few interview exchanges
    test_responses = [
        "I'm a software engineer with 5 years of experience in Python and web development.",
        "I've worked at two startups building scalable web applications.",
        "My main strengths are problem-solving and working with distributed systems."
    ]
    
    print("\n" + "="*50)
    print("TESTING INTERVIEW CONVERSATION")
    print("="*50)
    
    print(f"[INTERVIEWER]: {opening_question}")
    
    for i, response in enumerate(test_responses):
        print(f"[INTERVIEWEE]: {response}")
        
        try:
            agent_name, strategy, question = orchestrator.process_turn(response)
            print(f"[INTERVIEWER]: {question}")
            print(f"  (Topic: {interviewer.get_current_topic()['topic']}, Exchanges: {interviewer.exchanges_on_current_topic})")
        except Exception as e:
            print(f"❌ Error processing turn {i+1}: {e}")
            return False
    
    print("\n✅ Interview mode test completed successfully!")
    print(f"Final topic: {interviewer.get_current_topic()['topic']}")
    print(f"Total exchanges on current topic: {interviewer.exchanges_on_current_topic}")
    
    return True


if __name__ == "__main__":
    try:
        success = test_interview_mode()
        if success:
            print("\n🎉 All tests passed! Interview mode is working correctly.")
        else:
            print("\n❌ Tests failed!")
            sys.exit(1)
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)