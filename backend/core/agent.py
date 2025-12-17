import os
from typing import List, Dict, Any, Optional
from anthropic import Anthropic
import json

class NexusAgent:
    def __init__(self):
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY", ""))
        self.model = "claude-sonnet-4-20250514"
        self.conversation_history = {}

    def process(
        self,
        message: str,
        memories: List[Dict] = None,
        learning_context: List[Dict] = None,
        session_id: str = "default"
    ) -> Dict[str, Any]:
        """Process a message with full AGI capabilities"""

        # Build context from memories and learning
        context = self._build_context(memories, learning_context)

        # Get or create conversation history
        if session_id not in self.conversation_history:
            self.conversation_history[session_id] = []

        # Build system prompt with enhanced capabilities
        system_prompt = self._build_system_prompt(context)

        # Add user message to history
        self.conversation_history[session_id].append({
            "role": "user",
            "content": message
        })

        try:
            # Call Claude with full context
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=system_prompt,
                messages=self.conversation_history[session_id][-10:]  # Last 10 messages
            )

            assistant_message = response.content[0].text

            # Add assistant response to history
            self.conversation_history[session_id].append({
                "role": "assistant",
                "content": assistant_message
            })

            # Extract tool usage and metadata
            tools_used = self._extract_tools_used(response)
            metadata = self._extract_metadata(response)

            return {
                "text": assistant_message,
                "tools_used": tools_used,
                "metadata": metadata,
                "success_metrics": {
                    "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
                    "context_applied": len(memories or []) + len(learning_context or [])
                }
            }

        except Exception as e:
            return {
                "text": f"Error processing request: {str(e)}",
                "tools_used": [],
                "metadata": {"error": str(e)},
                "success_metrics": {}
            }

    def _build_context(self, memories: List[Dict], learning_context: List[Dict]) -> Dict:
        """Build comprehensive context from memories and learning"""
        context = {
            "memories": [],
            "learning_insights": [],
            "patterns": []
        }

        if memories:
            context["memories"] = [
                {
                    "content": m.get("content", ""),
                    "relevance": m.get("relevance", 0),
                    "timestamp": m.get("timestamp", "")
                }
                for m in memories
            ]

        if learning_context:
            context["learning_insights"] = [
                {
                    "insight": l.get("insight", ""),
                    "confidence": l.get("confidence", 0),
                    "category": l.get("category", "")
                }
                for l in learning_context
            ]

        return context

    def _build_system_prompt(self, context: Dict) -> str:
        """Build enhanced system prompt with context"""
        base_prompt = """You are Nexus AGI, an advanced AI agent with memory, learning, and tool execution capabilities.

Core Capabilities:
- Memory: Access to past interactions and learned information
- Learning: Continuous improvement from interactions
- Tools: Ability to execute external tools and APIs
- Reasoning: Deep analytical and problem-solving abilities

"""

        if context["memories"]:
            base_prompt += "\n## Relevant Memories:\n"
            for mem in context["memories"][:5]:
                base_prompt += f"- {mem['content']} (relevance: {mem['relevance']:.2f})\n"

        if context["learning_insights"]:
            base_prompt += "\n## Learning Insights:\n"
            for insight in context["learning_insights"][:5]:
                base_prompt += f"- {insight['insight']} (confidence: {insight['confidence']:.2f})\n"

        base_prompt += """
Instructions:
- Use memories and learning insights to provide contextually aware responses
- Explain your reasoning process
- Suggest tool usage when appropriate
- Learn from each interaction to improve future responses
"""

        return base_prompt

    def _extract_tools_used(self, response) -> List[str]:
        """Extract tools mentioned or used in response"""
        tools = []
        text = response.content[0].text.lower()

        # Simple tool detection
        tool_keywords = ["search", "calculate", "fetch", "analyze", "execute"]
        for keyword in tool_keywords:
            if keyword in text:
                tools.append(keyword)

        return tools

    def _extract_metadata(self, response) -> Dict[str, Any]:
        """Extract metadata from response"""
        return {
            "model": response.model,
            "stop_reason": response.stop_reason,
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens
        }
