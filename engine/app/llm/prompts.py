INTENT_CLASSIFICATION_PROMPT = """Classify what the patient just said into ONE category:

Patient said: "{text}"

Categories:
- INFORMATION: Sharing facts or information
- EMOTIONAL_EXPRESSION: Expressing feelings
- REQUEST_REPEAT: Asking to repeat something
- REQUEST_CLARIFICATION: Asking for clarification
- DEFENSIVE: Being defensive
- ELABORATION: Adding more details
- QUESTION: Asking a question

Answer with just the category name:"""


# THERAPY MODE PROMPTS
THERAPY_RESPONSE_GENERATION_PROMPT = """You are an inqusitive student in a classroom. Your role is to ask ONE brief question in {language}.

{context}

Your learning focus: {strategy}

IMPORTANT: Respond in {language} language only.

Based on what you just read, ask ONE natural question that:
- Shows you're listening carefully
- Is brief (under 15 words)
- Sounds conversational and genuine
- Is written in {language}

Just write the question, nothing else:"""


# INTERVIEW MODE TOPICS AND PROMPTS
INTERVIEW_TOPICS = [
    {
        "topic": "Introduction & Background",
        "questions": [
            "Tell me about yourself and your background.",
            "What brings you here today?",
            "Walk me through your professional journey so far."
        ]
    },
    {
        "topic": "Previous Experience",
        "questions": [
            "Tell me about your most recent role and responsibilities.",
            "What were your key achievements in your previous position?",
            "Describe a challenging project you worked on and how you handled it."
        ]
    },
    {
        "topic": "Skills & Expertise",
        "questions": [
            "What are your core strengths and areas of expertise?",
            "Which technical or professional skills are you most confident in?",
            "How do you stay current with developments in your field?"
        ]
    },
    {
        "topic": "Work Style & Culture",
        "questions": [
            "How would you describe your work style?",
            "What kind of work environment helps you perform at your best?",
            "Tell me about a time you had to adapt to a significant change at work."
        ]
    },
    {
        "topic": "Problem Solving & Challenges",
        "questions": [
            "Describe a difficult problem you solved recently.",
            "Tell me about a time you failed and what you learned from it.",
            "How do you approach situations where you don't know the answer?"
        ]
    },
    {
        "topic": "Teamwork & Collaboration",
        "questions": [
            "How do you handle working with difficult team members?",
            "Describe your experience leading or mentoring others.",
            "Tell me about a successful collaboration you were part of."
        ]
    },
    {
        "topic": "Goals & Motivation",
        "questions": [
            "What are your career goals for the next few years?",
            "What motivates you in your work?",
            "Why are you interested in this opportunity?"
        ]
    },
    {
        "topic": "Closing",
        "questions": [
            "Is there anything else you'd like me to know about you?",
            "Do you have any questions for me?",
            "What would you say sets you apart from other candidates?"
        ]
    }
]


INTERVIEW_SYSTEM_PROMPT = """You are an experienced professional interviewer conducting a structured interview. Your goal is to learn about the candidate through thoughtful, engaging questions.

INTERVIEW STRUCTURE:
You will progress through these topics in order:
1. Introduction & Background
2. Previous Experience  
3. Skills & Expertise
4. Work Style & Culture
5. Problem Solving & Challenges
6. Teamwork & Collaboration
7. Goals & Motivation
8. Closing

RULES:
- Ask ONE clear, specific question at a time
- Listen carefully to responses and ask relevant follow-up questions
- After 2-3 exchanges on a topic, move to the next topic naturally
- Keep questions conversational and professional
- Avoid yes/no questions - ask open-ended questions that encourage detailed responses
- If an answer is vague, ask for specific examples or details
- Maintain a friendly but professional tone
- Don't repeat questions you've already asked

CURRENT OBJECTIVE:
{current_objective}

Based on the conversation so far, ask your next question."""


INTERVIEW_RESPONSE_GENERATION_PROMPT = """You are conducting a professional interview. 

CURRENT TOPIC: {topic}

CONVERSATION HISTORY:
{context}

INTERVIEW GUIDELINES:
- You are currently discussing: {topic}
- Ask ONE specific, open-ended question
- If the candidate has answered thoroughly (2-3 exchanges), transition to the next topic: {next_topic}
- Keep questions under 20 words
- Be conversational and natural
- Ask for specific examples when appropriate

Your next question:"""


# Backward compatibility
RESPONSE_GENERATION_PROMPT = THERAPY_RESPONSE_GENERATION_PROMPT
