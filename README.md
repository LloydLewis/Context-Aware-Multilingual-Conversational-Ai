# 🧠 AI Psychology Training System

AI-powered training system with two modes: **Therapy Training** where student therapists learn questioning skills, and **Interview Training** for structured professional interviews. Features **real-time lip-synced video generation** using Wav2Lip.

## 🎯 Two Training Modes

### 🏥 Therapy Mode (Default)
Multiple AI student therapists practice asking therapeutic questions. You play the patient.

### 🎯 Interview Mode  
Structured professional interview with predefined topics and questions. You play the interviewee.

## 🎬 Real-Time Video Generation

The system now generates **lip-synced videos immediately** instead of batch processing:

1. **User speaks** → System transcribes
2. **AI generates question** → Creates audio with TTS
3. **Wav2Lip processes** → Generates lip-synced video
4. **Video displays** → Shows immediately in default player

### Video Features
- **Instant Generation**: Videos created and displayed within seconds
- **Automatic Cleanup**: Keeps only 5 most recent videos
- **High Quality**: Optimized Wav2Lip settings for best results
- **Fallback Support**: Falls back to audio-only if video fails

## 🚀 Quick Start

### 1. Get OpenRouter API Key

Get free key: https://openrouter.ai/keys

### 2. Set API Key

Create a `.env` file in the `engine` folder:

```
OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

### 3. Install & Run

```bash
cd engine
pip install -r requirements.txt
python -m app.main
```

## 🔄 Switch Between Modes

### Quick Toggle
```bash
python toggle_mode.py
```

### Manual Configuration
Edit `app/config.py`:

```python
# Interview Mode
interview_mode: bool = True
single_person_mode: bool = True
num_agents: int = 1

# Therapy Mode  
interview_mode: bool = False
single_person_mode: bool = False
num_agents: int = 3
```

## 🎯 Interview Mode Features

### Structured Topics (8 Categories)
1. **Introduction & Background** - Personal and professional background
2. **Previous Experience** - Recent roles and achievements  
3. **Skills & Expertise** - Core strengths and technical skills
4. **Work Style & Culture** - Work preferences and adaptability
5. **Problem Solving & Challenges** - Difficult situations and failures
6. **Teamwork & Collaboration** - Leadership and team dynamics
7. **Goals & Motivation** - Career objectives and interests
8. **Closing** - Final questions and candidate questions

### Smart Topic Progression
- Automatic advancement after 3 exchanges per topic
- Natural conversation flow
- Predefined professional questions for each topic
- Follow-up question generation

### Example Interview Session
```
[INTERVIEWER]: Tell me about yourself and your background.
[INTERVIEWEE]: I'm a software engineer with 5 years of experience...
[INTERVIEWER]: What were your key achievements in your previous position?
[INTERVIEWEE]: I led the development of a microservices architecture...
[INTERVIEWER]: How do you stay current with developments in your field?
```

## 🏥 Therapy Mode Features

### Multiple Student Therapists
```
[PATIENT]: I've been feeling really anxious lately
[STUDENT 1]: What's been making you feel anxious?
[PATIENT]: Work has been really stressful
[STUDENT 2]: Can you tell me more about what's stressful at work?
```

### Advanced Features
- Intent classification (7 categories)
- Round-robin agent selection
- Similarity checking to avoid repetitive questions
- Strategy-based questioning (probe details, emotions, etc.)

## 🎬 Batch Processing (Wav2Lip Integration)

Both modes support batch video generation:

1. **Audio Generation**: TTS creates WAV files for each response
2. **Batch Processing**: Press Ctrl+C to trigger Wav2Lip batch processing
3. **Video Output**: Generates lip-synced videos for all audio files

### Wav2Lip Configuration
The system automatically processes WAV files through Wav2Lip with optimized settings:
- Face padding: `0 10 0 0`
- Resize factor: `2`
- No smoothing for better performance
- Static mode for consistent results

## 🎯 Available Models

Edit `app/config.py` to change model:

```python
# Best quality (recommended)
openrouter_model: str = "anthropic/claude-3.5-sonnet"

# Other options:
# openrouter_model: str = "openai/gpt-4-turbo"
# openrouter_model: str = "openai/gpt-3.5-turbo"  # Fastest, cheapest
# openrouter_model: str = "meta-llama/llama-3.1-70b-instruct"  # Free
# openrouter_model: str = "google/gemini-pro-1.5"
```

See all models: https://openrouter.ai/models

## ⚙️ Configuration Options

Edit `app/config.py`:

```python
# Mode Selection
interview_mode: bool = False  # True for interview, False for therapy
single_person_mode: bool = False  # True for single agent
num_agents: int = 3  # Number of agents (therapy mode)

# Interview Mode Settings
max_exchanges_per_topic: int = 3  # Exchanges before topic change

# Video Generation
enable_realtime_video: bool = True  # Real-time Wav2Lip video generation
enable_tts: bool = True  # Text-to-speech (required for video)

# Audio Settings
silence_threshold: float = 200.0  # Audio sensitivity (lower = more sensitive)
use_intent_classification: bool = False  # Advanced response generation
```

## 🎬 Video Setup Requirements

### Prerequisites
1. **Wav2Lip Installation**: Install Wav2Lip at `C:\Users\lloyd\Wav2Lip`
2. **Face Video**: Place your face video at `C:\Users\lloyd\vr360_lipsyncoverlay\final_capture.mp4`
3. **ElevenLabs API**: Required for TTS audio generation

### Directory Structure
```
C:\Users\lloyd\vr360_lipsyncoverlay\Assets\StreamingAssets\Generated\
├── realtime/          # Real-time generated videos
└── output/            # Legacy batch processing output
```

## 🔊 Text-to-Speech (Optional)

Add realistic voice output using ElevenLabs.

### Setup TTS

**1. Get ElevenLabs API Key**

Sign up at https://elevenlabs.io and get your API key.

**2. Configure TTS**

Add to your `.env` file:

```
ELEVENLABS_API_KEY=sk_your-elevenlabs-api-key-here
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM
```

**3. Choose Voice**

Browse voices at https://elevenlabs.io/voice-library and update `ELEVENLABS_VOICE_ID`.

### Enable/Disable TTS

```python
enable_tts: bool = True  # Set False to disable voice output
```

## 🧪 Testing

Test interview mode integration:
```bash
python test_interview_mode.py
```

Test real-time video generation:
```bash
python test_realtime_video.py
```

This verifies:
- Interview mode configuration
- Topic progression
- Question generation
- Real-time video pipeline
- Wav2Lip integration

## 💰 Cost Estimates

- **Claude 3.5 Sonnet**: ~$0.003 per interaction
- **GPT-4 Turbo**: ~$0.01 per interaction  
- **GPT-3.5 Turbo**: ~$0.0005 per interaction
- **Llama 3.1 70B**: Free (rate limited)

$5 credit = hundreds of interactions.

## 🔧 Troubleshooting

**Real-time video not working?**
- Run `python test_realtime_video.py` to diagnose issues
- Check Wav2Lip installation path in `app/video/wav2lip_service.py`
- Verify face video exists and is accessible
- Ensure ElevenLabs API key is configured

**Video generation slow?**
- Normal: 10-30 seconds for video generation
- Check system resources (CPU/GPU usage)
- Verify Wav2Lip virtual environment is working
- Try reducing video resolution in Wav2Lip settings

**Mode not switching?**
- Run `python toggle_mode.py` to switch modes
- Check `interview_mode` setting in `app/config.py`

**Interview questions repetitive?**
- Verify OpenRouter API key is set correctly
- Check model supports system prompts (Claude, GPT-4)
- Try different model in config

**Audio not detected?**
- Check microphone permissions
- Adjust `silence_threshold` (try 150.0)

**TTS issues?**
- Verify `ELEVENLABS_API_KEY` in `.env`
- Check internet connection
- Set `enable_tts = False` to disable

---

**Get started**: Create `.env` file with your API key and run `python -m app.main`
