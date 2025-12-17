from typing import Dict, Any, List, Callable
import json
from datetime import datetime
import requests

class ToolRegistry:
    def __init__(self):
        self.tools = {}
        self.usage_stats = {}
        self._register_default_tools()

    def _register_default_tools(self):
        """Register default tools"""

        self.register_tool(
            name="web_search",
            description="Search the web for information",
            function=self._web_search,
            parameters={"query": "string"}
        )

        self.register_tool(
            name="calculator",
            description="Perform mathematical calculations",
            function=self._calculator,
            parameters={"expression": "string"}
        )

        self.register_tool(
            name="text_analyzer",
            description="Analyze text for sentiment, keywords, etc.",
            function=self._text_analyzer,
            parameters={"text": "string", "analysis_type": "string"}
        )

        self.register_tool(
            name="data_fetcher",
            description="Fetch data from APIs",
            function=self._data_fetcher,
            parameters={"url": "string", "method": "string"}
        )

    def register_tool(
        self,
        name: str,
        description: str,
        function: Callable,
        parameters: Dict[str, str]
    ):
        """Register a new tool"""
        self.tools[name] = {
            "name": name,
            "description": description,
            "function": function,
            "parameters": parameters,
            "registered_at": datetime.utcnow().isoformat()
        }
        self.usage_stats[name] = {"total_calls": 0, "successful_calls": 0, "failed_calls": 0}

    def execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool with given parameters"""

        if tool_name not in self.tools:
            raise ValueError(f"Tool '{tool_name}' not found")

        tool = self.tools[tool_name]
        self.usage_stats[tool_name]["total_calls"] += 1

        try:
            result = tool["function"](**parameters)
            self.usage_stats[tool_name]["successful_calls"] += 1
            return {
                "success": True,
                "result": result,
                "tool": tool_name,
                "timestamp": datetime.utcnow().isoformat()
            }
        except Exception as e:
            self.usage_stats[tool_name]["failed_calls"] += 1
            return {
                "success": False,
                "error": str(e),
                "tool": tool_name,
                "timestamp": datetime.utcnow().isoformat()
            }

    def get_all_tools(self) -> List[Dict]:
        """Get all registered tools"""
        return [
            {
                "name": tool["name"],
                "description": tool["description"],
                "parameters": tool["parameters"],
                "usage": self.usage_stats[name]
            }
            for name, tool in self.tools.items()
        ]

    def get_usage_stats(self) -> Dict[str, Any]:
        """Get usage statistics for all tools"""
        return self.usage_stats

    # Tool implementations

    def _web_search(self, query: str) -> Dict[str, Any]:
        """Simulate web search (placeholder implementation)"""
        return {
            "query": query,
            "results": [
                {"title": f"Result for {query}", "url": "https://example.com", "snippet": "Example snippet"},
            ],
            "note": "This is a placeholder. Integrate with real search API."
        }

    def _calculator(self, expression: str) -> Dict[str, Any]:
        """Evaluate mathematical expression"""
        try:
            # Safe evaluation (limited to basic math)
            allowed_chars = set("0123456789+-*/(). ")
            if not all(c in allowed_chars for c in expression):
                raise ValueError("Invalid characters in expression")

            result = eval(expression, {"__builtins__": {}}, {})
            return {
                "expression": expression,
                "result": result
            }
        except Exception as e:
            raise ValueError(f"Calculation error: {str(e)}")

    def _text_analyzer(self, text: str, analysis_type: str = "sentiment") -> Dict[str, Any]:
        """Analyze text (basic implementation)"""

        if analysis_type == "sentiment":
            # Simple sentiment analysis
            positive_words = ["good", "great", "excellent", "happy", "love", "wonderful"]
            negative_words = ["bad", "terrible", "hate", "awful", "horrible", "poor"]

            text_lower = text.lower()
            pos_count = sum(word in text_lower for word in positive_words)
            neg_count = sum(word in text_lower for word in negative_words)

            if pos_count > neg_count:
                sentiment = "positive"
            elif neg_count > pos_count:
                sentiment = "negative"
            else:
                sentiment = "neutral"

            return {
                "text": text,
                "analysis_type": analysis_type,
                "sentiment": sentiment,
                "positive_score": pos_count,
                "negative_score": neg_count
            }

        elif analysis_type == "keywords":
            # Simple keyword extraction
            words = text.lower().split()
            word_freq = {}
            for word in words:
                if len(word) > 4:  # Only words longer than 4 chars
                    word_freq[word] = word_freq.get(word, 0) + 1

            keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:5]

            return {
                "text": text,
                "analysis_type": analysis_type,
                "keywords": [k[0] for k in keywords]
            }

        else:
            return {
                "text": text,
                "analysis_type": analysis_type,
                "word_count": len(text.split()),
                "char_count": len(text)
            }

    def _data_fetcher(self, url: str, method: str = "GET") -> Dict[str, Any]:
        """Fetch data from an API"""
        try:
            if method.upper() == "GET":
                response = requests.get(url, timeout=10)
            elif method.upper() == "POST":
                response = requests.post(url, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")

            return {
                "url": url,
                "status_code": response.status_code,
                "data": response.json() if response.headers.get("content-type") == "application/json" else response.text[:500]
            }
        except Exception as e:
            raise ValueError(f"Fetch error: {str(e)}")
