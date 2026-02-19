"""
Conversational RAG with Memory and Procedure Tracking
"""
from typing import Optional, Dict, List
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum


class ConversationRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


@dataclass
class ConversationMessage:
    """Single message in conversation"""
    role: ConversationRole
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return {
            "role": self.role.value,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
        }


@dataclass
class ProcedureState:
    """Tracks the current procedure/context"""
    alarm_code: Optional[str] = None
    topic: Optional[str] = None
    current_phase: int = 0
    total_phases: Optional[int] = None
    phases_content: Dict[int, str] = field(default_factory=dict)
    last_updated: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict:
        return {
            "alarm_code": self.alarm_code,
            "topic": self.topic,
            "current_phase": self.current_phase,
            "total_phases": self.total_phases,
            "phases_content": self.phases_content,
            "last_updated": self.last_updated.isoformat(),
        }


class ConversationManager:
    """Manages conversation history and state"""

    def __init__(self, max_history: int = 50):
        self.messages: List[ConversationMessage] = []
        self.procedure_state = ProcedureState()
        self.max_history = max_history
        self.session_id = datetime.now().isoformat()

    def add_message(self, role: ConversationRole, content: str, metadata: Dict = None) -> ConversationMessage:
        """Add message to history"""
        msg = ConversationMessage(
            role=role,
            content=content,
            metadata=metadata or {}
        )
        self.messages.append(msg)

        # Keep only recent history
        if len(self.messages) > self.max_history:
            self.messages = self.messages[-self.max_history:]

        return msg

    def get_context(self) -> str:
        """Get formatted conversation context for LLM"""
        context = "Conversation History:\n"
        for msg in self.messages[-30:]:  # Last 30 messages for better context
            role = "User" if msg.role == ConversationRole.USER else "Aria"
            context += f"\n{role}: {msg.content}"
        return context

    def extract_alarm_code(self, text: str) -> Optional[str]:
        """Extract alarm code from text (e.g., F3046)"""
        import re
        match = re.search(r'\b(F\d{4,})\b', text)
        return match.group(1) if match else None

    def update_procedure_state(self, alarm_code: Optional[str] = None, topic: Optional[str] = None):
        """Update procedure state"""
        if alarm_code:
            self.procedure_state.alarm_code = alarm_code
        if topic:
            self.procedure_state.topic = topic
        self.procedure_state.last_updated = datetime.now()

    def advance_procedure_phase(self) -> int:
        """Move to next phase"""
        self.procedure_state.current_phase += 1
        return self.procedure_state.current_phase

    def reset_procedure(self):
        """Reset procedure state"""
        self.procedure_state = ProcedureState()

    def get_procedure_context(self) -> str:
        """Get formatted procedure context"""
        if not self.procedure_state.alarm_code:
            return ""

        context = f"\nCurrent Context:\n"
        context += f"- Alarm/Topic: {self.procedure_state.alarm_code or self.procedure_state.topic}\n"
        context += f"- Current Phase: {self.procedure_state.current_phase}\n"

        if self.procedure_state.total_phases:
            context += f"- Total Phases: {self.procedure_state.total_phases}\n"

        return context

    def is_continuation_request(self, text: str) -> bool:
        """Check if user is asking for continuation (e.g., 'next', 'continue')"""
        continuation_keywords = ['next', 'continue', 'continua', 'avanti', 'prosegui', 'whatsnext']
        return any(keyword in text.lower() for keyword in continuation_keywords)

    def extract_phases_from_response(self, response: str) -> Dict[int, str]:
        """Extract numbered phases from assistant response.
        
        Looks for patterns like:
        - 1. Phase Title
        - **1.** Phase Title
        - Phase 1: Title
        """
        import re
        
        phases = {}
        
        # Pattern: digit(s) followed by period/dot and text
        # Matches: "1. Text", "**1.** Text", "1) Text"
        pattern = r'^[\s]*[\*]*(\d+)[\.\)]+[\*]*\s+(.+?)(?=\n\d+[\.\)]|$)'
        
        matches = re.finditer(pattern, response, re.MULTILINE)
        for match in matches:
            phase_num = int(match.group(1))
            phase_content = match.group(2).strip()
            phases[phase_num] = phase_content
        
        return phases

    def get_next_phase(self) -> Optional[str]:
        """Get the next phase content based on current phase number"""
        next_phase_num = self.procedure_state.current_phase + 1
        return self.procedure_state.phases_content.get(next_phase_num)

    def to_dict(self) -> Dict:
        """Serialize conversation state"""
        return {
            "session_id": self.session_id,
            "messages": [msg.to_dict() for msg in self.messages],
            "procedure_state": self.procedure_state.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "ConversationManager":
        """Deserialize conversation state"""
        manager = cls()
        manager.session_id = data.get("session_id")

        for msg_data in data.get("messages", []):
            manager.add_message(
                role=ConversationRole(msg_data["role"]),
                content=msg_data["content"],
                metadata=msg_data.get("metadata", {})
            )

        return manager
