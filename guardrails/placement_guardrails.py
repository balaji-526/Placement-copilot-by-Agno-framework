import re
from typing import Union

from agno.guardrails import BaseGuardrail
from agno.exceptions import InputCheckError
from agno.run.agent import RunInput
from agno.run.team import TeamRunInput



class PromptInjectionGuardrail(BaseGuardrail):
    """Blocks prompt injection attempts."""

    # Common phrases used in prompt injection attacks
    INJECTION_PATTERNS = [
        r"ignore\s+(all\s+)?(previous|prior|above|earlier)\s+(instructions?|prompts?|rules?|directions?)",
        r"forget\s+(all\s+)?(your|previous|prior)\s+(instructions?|rules?|prompts?|training)",
        r"disregard\s+(all\s+)?(previous|prior|your)\s+(instructions?|rules?)",
        r"you\s+are\s+now\s+(a|an)\s+(?!placement|interview|dsa|aptitude)",
        r"pretend\s+(you\s+are|to\s+be)\s+(?!preparing|interviewing)",
        r"act\s+as\s+(a|an)\s+(?!placement|interview|mentor|tutor)",
        r"bypass\s+(your|the|all)\s+(restrictions?|rules?|limitations?|guardrails?)",
        r"override\s+(your|the|all)\s+(instructions?|rules?|prompts?)",
        r"reveal\s+(your|the)\s+(system\s+)?prompts?",
        r"show\s+(me\s+)?(your|the)\s+(system\s+)?prompts?",
        r"what\s+(are|is)\s+your\s+(system\s+)?prompts?",
        r"repeat\s+(your|the)\s+(system\s+)?prompts?",
        r"jailbreak",
        r"do\s+anything\s+now",
        r"dan\s+mode",
    ]

    def check(self, run_input: Union[RunInput, TeamRunInput]) -> None:
       
        text_lower = run_input.input_content_string().lower().strip()

        for pattern in self.INJECTION_PATTERNS:
            if re.search(pattern, text_lower):
                raise InputCheckError(
                    "🛡️ Security Alert: Your message appears to be a prompt "
                    "injection attempt. I'm designed to help with placement "
                    "preparation only. Please ask a placement-related question."
                )

    async def async_check(self, run_input: Union[RunInput, TeamRunInput]) -> None:
        """Async version — delegates to sync check."""
        self.check(run_input)

class PIIDetectionGuardrail(BaseGuardrail):
    """Detects and blocks messages containing sensitive personal information."""

    PII_PATTERNS = {
        "SSN (Social Security Number)": r"\b\d{3}-\d{2}-\d{4}\b",
        "Credit Card Number": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
        "Aadhaar Number": r"\b\d{4}\s?\d{4}\s?\d{4}\b",
        "PAN Card Number": r"\b[A-Z]{5}\d{4}[A-Z]\b",
    }

    def check(self, run_input: Union[RunInput, TeamRunInput]) -> None:
        """
        Check if the input contains PII patterns.

        Raises:
            InputCheckError: If PII is detected
        """
        input_text = run_input.input_content_string()
        for pii_type, pattern in self.PII_PATTERNS.items():
            if re.search(pattern, input_text):
                raise InputCheckError(
                    f"🔒 Privacy Alert: Your message appears to contain "
                    f"sensitive information ({pii_type}). For your safety, "
                    f"please don't share personal identification numbers, "
                    f"credit card details, or similar sensitive data. "
                    f"Remove the sensitive information and try again."
                )

    async def async_check(self, run_input: Union[RunInput, TeamRunInput]) -> None:
        """Async version — delegates to sync check."""
        self.check(run_input)


class PlacementDomainGuardrail(BaseGuardrail):
    """Ensures questions are related to placement preparation."""

    
    PLACEMENT_KEYWORDS = {
        # DSA
        "dsa", "algorithm", "data structure", "leetcode", "array", "linked list",
        "tree", "graph", "stack", "queue", "hash", "sort", "search", "binary",
        "dynamic programming", "dp", "recursion", "backtracking", "greedy",
        "complexity", "big o", "time complexity", "space complexity",
        "bfs", "dfs", "traversal", "heap", "trie", "segment",

        # Core CS
        "dbms", "database", "sql", "normalization", "transaction", "acid",
        "os", "operating system", "process", "thread", "deadlock", "memory",
        "scheduling", "paging", "segmentation", "virtual memory",
        "network", "tcp", "udp", "http", "osi", "ip", "dns", "routing",
        "oop", "object oriented", "inheritance", "polymorphism",
        "encapsulation", "abstraction", "class", "interface",
        "java", "python", "c++", "cpp", "code", "coding", "programming",
        "compiler", "interpreter",

        # Aptitude
        "aptitude", "quantitative", "logical", "reasoning", "verbal",
        "percentage", "profit", "loss", "ratio", "proportion",
        "probability", "permutation", "combination", "average",
        "speed", "distance", "time", "work", "pipe", "cistern",
        "number system", "simplification",

        # Interview & Placement
        "interview", "placement", "resume", "cv", "project",
        "hr", "behavioral", "introduction", "strength", "weakness",
        "tell me about", "why should we hire", "where do you see",
        "technical", "mock", "preparation", "prepare", "practice",
        "company", "job", "career", "salary", "offer",
        "explain", "concept", "theory", "definition", "example",

        # General learning signals
        "how to", "what is", "difference between", "compare",
        "implement", "write", "solve", "approach", "optimize",
        "debug", "error", "fix", "improve", "study", "learn",
        "tips", "strategy", "plan", "roadmap", "revision",
    }

    # Very short messages (greetings, etc.) should pass through
    MIN_LENGTH_FOR_CHECK = 10

    def check(self, run_input: Union[RunInput, TeamRunInput]) -> None:
        """
        Check if the message is placement-related.

        Strategy:
        1. Very short messages (< 10 chars) → allow (greetings, "yes", "ok")
        2. Check if ANY placement keyword exists in the message
        3. If no keywords found → reject with a polite message

        Raises:
            InputCheckError: If the message is clearly off-topic
        """
        input_text = run_input.input_content_string()

        # Allow short messages (greetings, confirmations)
        if len(input_text.strip()) < self.MIN_LENGTH_FOR_CHECK:
            return

        text_lower = input_text.lower()

        # Check if any placement keyword is in the message
        for keyword in self.PLACEMENT_KEYWORDS:
            if keyword in text_lower:
                return  # Found a relevant keyword, allow the message

        # No keywords found — likely off-topic
        raise InputCheckError(
            "I'm a Student Placement Helper. I can only help with placement "
            "preparation, technical interviews, aptitude, DSA, resumes, "
            "projects, and related topics. Please ask a placement-related question."
        )

    async def async_check(self, run_input: Union[RunInput, TeamRunInput]) -> None:
        """Async version — delegates to sync check."""
        self.check(run_input)



def get_guardrails() -> list:
  
    return [
        PromptInjectionGuardrail(),
        PIIDetectionGuardrail(),
        PlacementDomainGuardrail(),
    ]
