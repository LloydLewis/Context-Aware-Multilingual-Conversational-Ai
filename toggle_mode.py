#!/usr/bin/env python3
"""
Simple script to toggle between interview and structured interview modes
"""

import os
import sys

def toggle_interview_mode():
    config_path = os.path.join(os.path.dirname(__file__), 'app', 'config.py')
    
    if not os.path.exists(config_path):
        print("❌ Config file not found!")
        return
    
    # Read current config
    with open(config_path, 'r') as f:
        content = f.read()
    
    # Check current mode
    if 'interview_mode: bool = True' in content:
        # Switch to interview mode
        new_content = content.replace(
            'interview_mode: bool = True',
            'interview_mode: bool = False'
        )
        new_content = new_content.replace(
            'single_person_mode: bool = True',
            'single_person_mode: bool = False'
        )
        new_content = new_content.replace(
            'num_agents: int = 1',
            'num_agents: int = 3'
        )
        mode = "INTERVIEW"
    else:
        # Switch to interview mode
        new_content = content.replace(
            'interview_mode: bool = False',
            'interview_mode: bool = True'
        )
        new_content = new_content.replace(
            'single_person_mode: bool = False',
            'single_person_mode: bool = True'
        )
        new_content = new_content.replace(
            'num_agents: int = 3',
            'num_agents: int = 1'
        )
        mode = "INTERVIEW"
    
    # Write updated config
    with open(config_path, 'w') as f:
        f.write(new_content)
    
    print(f"✅ Switched to {mode} mode!")
    print(f"📁 Updated: {config_path}")
    
    if mode == "INTERVIEW":
        print("\n🎯 INTERVIEW MODE FEATURES:")
        print("  • Structured interview topics (8 categories)")
        print("  • Professional interview questions")
        print("  • Automatic topic progression")
        print("  • Single interviewer agent")
        print("  • Real-time lip-synced video generation")
    else:
        print("\n🏥 INTERVIEW MODE FEATURES:")
        print("  • Multiple interviewer agents")
        print("  • Intent classification")
        print("  • Interview-focused prompts")
        print("  • Round-robin agent selection")
        print("  • Real-time lip-synced video generation")


if __name__ == "__main__":
    toggle_interview_mode()