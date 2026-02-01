from app.llm.prompts import (
    THERAPY_RESPONSE_GENERATION_PROMPT, 
    INTERVIEW_RESPONSE_GENERATION_PROMPT,
    INTERVIEW_TOPICS,
    INTERVIEW_SYSTEM_PROMPT
)


class Agent:
    def __init__(self, name: str, flan_client, mode: str = "interview"):
        self.name = name
        self.flan_client = flan_client
        self.mode = mode
        
        # Interview mode specific attributes
        if mode == "interview":
            self.current_topic_index = 0
            self.exchanges_on_current_topic = 0
            self.max_exchanges_per_topic = 3

    def get_current_topic(self):
        """Get the current interview topic"""
        if self.mode != "interview":
            return None
        if self.current_topic_index < len(INTERVIEW_TOPICS):
            return INTERVIEW_TOPICS[self.current_topic_index]
        return INTERVIEW_TOPICS[-1]  # Stay on closing topic

    def get_next_topic(self):
        """Get the next interview topic"""
        if self.mode != "interview":
            return None
        next_index = self.current_topic_index + 1
        if next_index < len(INTERVIEW_TOPICS):
            return INTERVIEW_TOPICS[next_index]["topic"]
        return "Closing remarks"

    def should_move_to_next_topic(self):
        """Check if we should move to the next interview topic"""
        if self.mode != "interview":
            return False
        return self.exchanges_on_current_topic >= self.max_exchanges_per_topic

    def move_to_next_topic(self):
        """Move to the next interview topic"""
        if self.mode != "interview":
            return
        if self.current_topic_index < len(INTERVIEW_TOPICS) - 1:
            self.current_topic_index += 1
            self.exchanges_on_current_topic = 0

    def get_opening_question(self):
        """Get the first question to start the interview"""
        if self.mode != "interview":
            return None
        topic = self.get_current_topic()
        return topic["questions"][0] if topic else None

    def select_strategy(self, context: str, intent: str) -> str:
        strategy_map = {
            "INFORMATION": "PROBE_DETAILS",
            "EMOTIONAL_EXPRESSION": "PROBE_EMOTION",
            "REQUEST_REPEAT": "CLARIFY",
            "REQUEST_CLARIFICATION": "CLARIFY",
            "DEFENSIVE": "PROBE_EMOTION",
            "ELABORATION": "REQUEST_EXAMPLE",
            "QUESTION": "CLARIFY"
        }
        
        return strategy_map.get(intent, "PROBE_DETAILS")

    def generate_response(self, context: str, intent: str = None, strategy: str = None, language: str = "English") -> str:
        if self.mode == "interview":
            return self._generate_interview_response(context, language)
        else:
            return self._generate_interview_response_alt(context, intent, strategy, language)

    def _generate_interview_response(self, context: str, language: str = "English") -> str:
        """Generate response for interview mode"""
        current_topic = self.get_current_topic()
        next_topic = self.get_next_topic()
        
        # Check if we should move to next topic
        if self.should_move_to_next_topic():
            self.move_to_next_topic()
            current_topic = self.get_current_topic()
            next_topic = self.get_next_topic()
        
        # Build the system prompt with current objective
        current_objective = f"Currently discussing: {current_topic['topic']}"
        if self.should_move_to_next_topic():
            current_objective += f"\nConsider transitioning to: {next_topic}"
        
        try:
            # Use system prompt if supported
            system_prompt = INTERVIEW_SYSTEM_PROMPT.format(current_objective=current_objective)
            
            prompt = INTERVIEW_RESPONSE_GENERATION_PROMPT.format(
                topic=current_topic['topic'],
                context=context,
                next_topic=next_topic
            )
            
            response = self.flan_client.generate(
                prompt, 
                max_new_tokens=40, 
                temperature=0.7,
                system_prompt=system_prompt
            )
            
            response = response.strip()
            if not response:
                # Fallback to a topic-appropriate question
                questions = current_topic.get("questions", [])
                if questions:
                    return questions[0]
                return "Can you tell me more about that?"
            
            # Ensure it's a question
            if not response.endswith('?'):
                question_words = ['what', 'how', 'why', 'when', 'where', 'who', 'can', 'could', 'would', 'do', 'does', 'did', 'is', 'are', 'was', 'were']
                first_word = response.split()[0].lower() if response.split() else ''
                if first_word in question_words:
                    response += '?'
            
            # Increment exchange counter
            self.exchanges_on_current_topic += 1
            
            return response
        except Exception as e:
            print(f"\n⚠ Error in interview response generation: {e}")
            # Fallback to predefined questions
            current_topic = self.get_current_topic()
            questions = current_topic.get("questions", [])
            if questions:
                return questions[0]
            return "Can you tell me more about that?"

    def _generate_interview_response_alt(self, context: str, intent: str, strategy: str, language: str = "English") -> str:
        """Generate response for interview mode (original functionality)"""
        if not strategy:
            strategy = self.select_strategy(context, intent)
            
        strategy_descriptions = {
            "CLARIFY": "Ask for clarification to understand better",
            "PROBE_DETAILS": "Ask about specific details they mentioned",
            "PROBE_EMOTION": "Explore their feelings and emotions",
            "CHALLENGE_ASSUMPTION": "Gently question their assumptions",
            "REQUEST_EXAMPLE": "Ask for a concrete example",
            "SUMMARIZE_CONFIRM": "Confirm your understanding",
            "FOLLOW_UP_QUESTION": "Follow up on what was just said"
        }
        
        strategy_desc = strategy_descriptions.get(strategy, "Ask a thoughtful question")
        
        try:
            prompt = THERAPY_RESPONSE_GENERATION_PROMPT.format(
                context=context,
                strategy=strategy_desc,
                language=language
            )
            response = self.flan_client.generate(prompt, max_new_tokens=40, temperature=0.9)
            
            response = response.strip()
            if not response:
                return "Can you tell me more about that?"
            
            if not response.endswith('?'):
                question_words = ['what', 'how', 'why', 'when', 'where', 'who', 'can', 'could', 'would', 'do', 'does', 'did', 'is', 'are', 'was', 'were']
                first_word = response.split()[0].lower() if response.split() else ''
                if first_word in question_words:
                    response += '?'
            
            return response
        except Exception as e:
            print(f"\n⚠ Error in interview response generation: {e}")
            return "How does that make you feel?"
