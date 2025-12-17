from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import os
from pathlib import Path
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

class MemoryManager:
    def __init__(self, storage_path: str = "data/memory"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.memories = self._load_memories()
        self.embeddings_cache = {}

    def _load_memories(self) -> List[Dict]:
        """Load memories from disk"""
        memory_file = self.storage_path / "memories.json"
        if memory_file.exists():
            with open(memory_file, 'r') as f:
                return json.load(f)
        return []

    def _save_memories(self):
        """Save memories to disk"""
        memory_file = self.storage_path / "memories.json"
        with open(memory_file, 'w') as f:
            json.dump(self.memories, f, indent=2)

    def store_interaction(
        self,
        session_id: str,
        user_message: str,
        agent_response: str,
        metadata: Dict[str, Any]
    ):
        """Store an interaction in memory"""
        memory = {
            "id": len(self.memories),
            "session_id": session_id,
            "timestamp": datetime.utcnow().isoformat(),
            "user_message": user_message,
            "agent_response": agent_response,
            "metadata": metadata,
            "type": "interaction"
        }

        self.memories.append(memory)
        self._save_memories()

        # Keep only last 1000 memories to prevent unbounded growth
        if len(self.memories) > 1000:
            self.memories = self.memories[-1000:]
            self._save_memories()

    def retrieve_memories(
        self,
        query: str,
        session_id: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict]:
        """Retrieve relevant memories using semantic similarity"""

        # Filter by session if provided
        relevant_memories = self.memories
        if session_id:
            relevant_memories = [m for m in self.memories if m.get("session_id") == session_id]

        if not relevant_memories:
            return []

        # Simple keyword matching (in production, use embeddings)
        query_lower = query.lower()
        scored_memories = []

        for memory in relevant_memories:
            score = 0
            content = f"{memory.get('user_message', '')} {memory.get('agent_response', '')}".lower()

            # Count keyword matches
            query_words = query_lower.split()
            for word in query_words:
                if len(word) > 3 and word in content:
                    score += 1

            if score > 0:
                scored_memories.append({
                    **memory,
                    "relevance": score / len(query_words) if query_words else 0
                })

        # Sort by relevance and recency
        scored_memories.sort(key=lambda x: (x["relevance"], x["timestamp"]), reverse=True)

        return scored_memories[:limit]

    def get_statistics(self) -> Dict[str, Any]:
        """Get memory statistics"""
        return {
            "total_memories": len(self.memories),
            "sessions": len(set(m.get("session_id") for m in self.memories)),
            "oldest_memory": self.memories[0]["timestamp"] if self.memories else None,
            "newest_memory": self.memories[-1]["timestamp"] if self.memories else None,
            "storage_size_mb": self._get_storage_size()
        }

    def _get_storage_size(self) -> float:
        """Get storage size in MB"""
        memory_file = self.storage_path / "memories.json"
        if memory_file.exists():
            return memory_file.stat().st_size / (1024 * 1024)
        return 0.0

    def clear_memories(self, session_id: Optional[str] = None):
        """Clear memories, optionally filtered by session"""
        if session_id:
            self.memories = [m for m in self.memories if m.get("session_id") != session_id]
        else:
            self.memories = []
        self._save_memories()

    def add_semantic_memory(
        self,
        content: str,
        memory_type: str,
        tags: List[str] = None,
        metadata: Dict[str, Any] = None
    ):
        """Add a semantic memory (facts, concepts, knowledge)"""
        memory = {
            "id": len(self.memories),
            "timestamp": datetime.utcnow().isoformat(),
            "content": content,
            "type": memory_type,
            "tags": tags or [],
            "metadata": metadata or {}
        }

        self.memories.append(memory)
        self._save_memories()
