from typing import List, Dict, Any
from datetime import datetime
import json
from pathlib import Path
from collections import defaultdict

class LearningSystem:
    def __init__(self, storage_path: str = "data/learning"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.insights = self._load_insights()
        self.patterns = self._load_patterns()
        self.performance_history = []

    def _load_insights(self) -> List[Dict]:
        """Load learning insights from disk"""
        insights_file = self.storage_path / "insights.json"
        if insights_file.exists():
            with open(insights_file, 'r') as f:
                return json.load(f)
        return []

    def _save_insights(self):
        """Save insights to disk"""
        insights_file = self.storage_path / "insights.json"
        with open(insights_file, 'w') as f:
            json.dump(self.insights, f, indent=2)

    def _load_patterns(self) -> Dict:
        """Load learned patterns from disk"""
        patterns_file = self.storage_path / "patterns.json"
        if patterns_file.exists():
            with open(patterns_file, 'r') as f:
                return json.load(f)
        return {
            "user_preferences": {},
            "interaction_patterns": {},
            "success_factors": []
        }

    def _save_patterns(self):
        """Save patterns to disk"""
        patterns_file = self.storage_path / "patterns.json"
        with open(patterns_file, 'w') as f:
            json.dump(self.patterns, f, indent=2)

    def learn_from_interaction(
        self,
        user_input: str,
        agent_output: str,
        success_metrics: Dict[str, Any]
    ):
        """Learn from a user-agent interaction"""

        # Analyze interaction patterns
        self._analyze_interaction_pattern(user_input, agent_output)

        # Update success metrics
        self._update_success_metrics(success_metrics)

        # Extract potential insights
        self._extract_insights(user_input, agent_output, success_metrics)

        self._save_patterns()

    def _analyze_interaction_pattern(self, user_input: str, agent_output: str):
        """Analyze patterns in user interactions"""

        # Detect query types
        query_type = self._classify_query(user_input)

        if query_type not in self.patterns["interaction_patterns"]:
            self.patterns["interaction_patterns"][query_type] = {
                "count": 0,
                "avg_response_length": 0,
                "success_rate": 0
            }

        pattern = self.patterns["interaction_patterns"][query_type]
        pattern["count"] += 1

        # Update average response length
        current_length = len(agent_output)
        pattern["avg_response_length"] = (
            (pattern["avg_response_length"] * (pattern["count"] - 1) + current_length)
            / pattern["count"]
        )

    def _classify_query(self, user_input: str) -> str:
        """Classify the type of user query"""
        user_input_lower = user_input.lower()

        if any(word in user_input_lower for word in ["what", "explain", "describe"]):
            return "informational"
        elif any(word in user_input_lower for word in ["how", "can you", "help me"]):
            return "instructional"
        elif any(word in user_input_lower for word in ["analyze", "evaluate", "assess"]):
            return "analytical"
        elif any(word in user_input_lower for word in ["create", "build", "make", "generate"]):
            return "creative"
        else:
            return "general"

    def _update_success_metrics(self, metrics: Dict[str, Any]):
        """Update performance metrics"""
        self.performance_history.append({
            "timestamp": datetime.utcnow().isoformat(),
            "metrics": metrics
        })

        # Keep only last 100 interactions
        if len(self.performance_history) > 100:
            self.performance_history = self.performance_history[-100:]

    def _extract_insights(self, user_input: str, agent_output: str, metrics: Dict):
        """Extract learning insights from interactions"""

        # Example: Detect if context significantly improved response
        context_applied = metrics.get("context_applied", 0)
        if context_applied > 3:
            self.add_insight(
                insight=f"High context utilization ({context_applied} items) improved response quality",
                category="context_usage",
                confidence=0.7
            )

    def add_insight(self, insight: str, category: str, confidence: float) -> str:
        """Add a learning insight"""
        insight_obj = {
            "id": len(self.insights),
            "timestamp": datetime.utcnow().isoformat(),
            "insight": insight,
            "category": category,
            "confidence": confidence,
            "applied_count": 0
        }

        self.insights.append(insight_obj)
        self._save_insights()

        # Keep only top 100 insights by confidence
        if len(self.insights) > 100:
            self.insights.sort(key=lambda x: x["confidence"], reverse=True)
            self.insights = self.insights[:100]
            self._save_insights()

        return str(insight_obj["id"])

    def get_relevant_insights(self, context: str, limit: int = 5) -> List[Dict]:
        """Get relevant learning insights for a given context"""

        if not self.insights:
            return []

        # Simple relevance scoring based on keyword matching
        context_lower = context.lower()
        scored_insights = []

        for insight in self.insights:
            score = insight["confidence"]

            # Boost score if categories or keywords match
            if insight["category"] in context_lower:
                score *= 1.5

            scored_insights.append({
                **insight,
                "relevance_score": score
            })

        # Sort by relevance and return top N
        scored_insights.sort(key=lambda x: x["relevance_score"], reverse=True)
        return scored_insights[:limit]

    def get_all_insights(self) -> List[Dict]:
        """Get all learning insights"""
        return sorted(self.insights, key=lambda x: x["confidence"], reverse=True)

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get learning performance metrics"""

        if not self.performance_history:
            return {
                "total_interactions": 0,
                "avg_context_usage": 0,
                "insights_learned": len(self.insights),
                "patterns_discovered": len(self.patterns["interaction_patterns"])
            }

        avg_tokens = sum(
            h["metrics"].get("tokens_used", 0)
            for h in self.performance_history
        ) / len(self.performance_history)

        avg_context = sum(
            h["metrics"].get("context_applied", 0)
            for h in self.performance_history
        ) / len(self.performance_history)

        return {
            "total_interactions": len(self.performance_history),
            "avg_tokens_per_interaction": avg_tokens,
            "avg_context_usage": avg_context,
            "insights_learned": len(self.insights),
            "patterns_discovered": len(self.patterns["interaction_patterns"]),
            "interaction_patterns": self.patterns["interaction_patterns"]
        }
