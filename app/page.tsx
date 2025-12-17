'use client'

import { useState, useEffect, useRef } from 'react'
import axios from 'axios'
import { Brain, MessageSquare, Database, TrendingUp, Wrench, BarChart3, Trash2, Send, Loader2 } from 'lucide-react'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface Message {
  role: 'user' | 'assistant'
  content: string
  timestamp?: string
  metadata?: any
}

interface MemoryItem {
  id: number
  user_message: string
  agent_response: string
  timestamp: string
  relevance?: number
}

interface Insight {
  id: number
  insight: string
  category: string
  confidence: number
  timestamp: string
}

interface Tool {
  name: string
  description: string
  parameters: Record<string, string>
  usage: {
    total_calls: number
    successful_calls: number
    failed_calls: number
  }
}

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [activeTab, setActiveTab] = useState<'chat' | 'memory' | 'learning' | 'tools' | 'analytics'>('chat')
  const [memories, setMemories] = useState<MemoryItem[]>([])
  const [insights, setInsights] = useState<Insight[]>([])
  const [tools, setTools] = useState<Tool[]>([])
  const [analytics, setAnalytics] = useState<any>(null)
  const [useMemory, setUseMemory] = useState(true)
  const [useLearning, setUseLearning] = useState(true)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    if (activeTab === 'memory') {
      fetchMemories()
    } else if (activeTab === 'learning') {
      fetchInsights()
    } else if (activeTab === 'tools') {
      fetchTools()
    } else if (activeTab === 'analytics') {
      fetchAnalytics()
    }
  }, [activeTab])

  const sendMessage = async () => {
    if (!input.trim() || loading) return

    const userMessage: Message = { role: 'user', content: input }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const response = await axios.post(`${API_URL}/api/chat`, {
        message: input,
        session_id: 'default',
        use_memory: useMemory,
        use_learning: useLearning
      })

      const assistantMessage: Message = {
        role: 'assistant',
        content: response.data.response,
        timestamp: response.data.timestamp,
        metadata: response.data.metadata
      }

      setMessages(prev => [...prev, assistantMessage])
    } catch (error) {
      console.error('Error sending message:', error)
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Error: Unable to connect to backend. Make sure the Python server is running on port 8000.'
      }])
    } finally {
      setLoading(false)
    }
  }

  const fetchMemories = async () => {
    try {
      const response = await axios.post(`${API_URL}/api/memory/query`, {
        query: '',
        limit: 20
      })
      setMemories(response.data.memories)
    } catch (error) {
      console.error('Error fetching memories:', error)
    }
  }

  const fetchInsights = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/learning/insights`)
      setInsights(response.data.insights)
    } catch (error) {
      console.error('Error fetching insights:', error)
    }
  }

  const fetchTools = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/tools`)
      setTools(response.data.tools)
    } catch (error) {
      console.error('Error fetching tools:', error)
    }
  }

  const fetchAnalytics = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/analytics`)
      setAnalytics(response.data)
    } catch (error) {
      console.error('Error fetching analytics:', error)
    }
  }

  const clearMemory = async () => {
    if (!confirm('Are you sure you want to clear all memories?')) return

    try {
      await axios.delete(`${API_URL}/api/memory/clear`)
      setMemories([])
      alert('Memory cleared successfully')
    } catch (error) {
      console.error('Error clearing memory:', error)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-black to-gray-900">
      {/* Header */}
      <header className="border-b border-gray-800 bg-black/50 backdrop-blur-sm">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <Brain className="w-8 h-8 text-purple-500" />
              <h1 className="text-2xl font-bold bg-gradient-to-r from-purple-500 to-blue-500 bg-clip-text text-transparent">
                Nexus AGI
              </h1>
            </div>
            <div className="text-sm text-gray-400">
              Advanced AI with Memory • Learning • Tools
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="border-b border-gray-800 bg-black/30">
        <div className="container mx-auto px-4">
          <div className="flex space-x-1">
            {[
              { id: 'chat', label: 'Chat', icon: MessageSquare },
              { id: 'memory', label: 'Memory', icon: Database },
              { id: 'learning', label: 'Learning', icon: TrendingUp },
              { id: 'tools', label: 'Tools', icon: Wrench },
              { id: 'analytics', label: 'Analytics', icon: BarChart3 },
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`flex items-center space-x-2 px-4 py-3 border-b-2 transition-colors ${
                  activeTab === tab.id
                    ? 'border-purple-500 text-purple-500'
                    : 'border-transparent text-gray-400 hover:text-gray-300'
                }`}
              >
                <tab.icon className="w-4 h-4" />
                <span>{tab.label}</span>
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-6">
        {activeTab === 'chat' && (
          <div className="max-w-4xl mx-auto">
            {/* Settings */}
            <div className="mb-4 flex space-x-4 text-sm">
              <label className="flex items-center space-x-2 text-gray-400 cursor-pointer">
                <input
                  type="checkbox"
                  checked={useMemory}
                  onChange={(e) => setUseMemory(e.target.checked)}
                  className="form-checkbox text-purple-500"
                />
                <span>Use Memory</span>
              </label>
              <label className="flex items-center space-x-2 text-gray-400 cursor-pointer">
                <input
                  type="checkbox"
                  checked={useLearning}
                  onChange={(e) => setUseLearning(e.target.checked)}
                  className="form-checkbox text-purple-500"
                />
                <span>Use Learning</span>
              </label>
            </div>

            {/* Messages */}
            <div className="bg-gray-900/50 rounded-lg border border-gray-800 h-[600px] flex flex-col">
              <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {messages.length === 0 && (
                  <div className="text-center text-gray-500 mt-20">
                    <Brain className="w-16 h-16 mx-auto mb-4 text-purple-500/50" />
                    <p className="text-lg">Start a conversation with Nexus AGI</p>
                    <p className="text-sm mt-2">Powered by memory, learning, and tool execution</p>
                  </div>
                )}
                {messages.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div
                      className={`max-w-[80%] rounded-lg px-4 py-3 ${
                        msg.role === 'user'
                          ? 'bg-purple-600 text-white'
                          : 'bg-gray-800 text-gray-100'
                      }`}
                    >
                      <p className="whitespace-pre-wrap">{msg.content}</p>
                      {msg.timestamp && (
                        <p className="text-xs opacity-50 mt-1">
                          {new Date(msg.timestamp).toLocaleTimeString()}
                        </p>
                      )}
                    </div>
                  </div>
                ))}
                {loading && (
                  <div className="flex justify-start">
                    <div className="bg-gray-800 rounded-lg px-4 py-3">
                      <Loader2 className="w-5 h-5 animate-spin text-purple-500" />
                    </div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>

              {/* Input */}
              <div className="border-t border-gray-800 p-4">
                <div className="flex space-x-2">
                  <input
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
                    placeholder="Type your message..."
                    className="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 focus:outline-none focus:border-purple-500"
                    disabled={loading}
                  />
                  <button
                    onClick={sendMessage}
                    disabled={loading || !input.trim()}
                    className="bg-purple-600 hover:bg-purple-700 disabled:bg-gray-700 disabled:cursor-not-allowed rounded-lg px-6 py-2 flex items-center space-x-2 transition-colors"
                  >
                    {loading ? (
                      <Loader2 className="w-5 h-5 animate-spin" />
                    ) : (
                      <Send className="w-5 h-5" />
                    )}
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'memory' && (
          <div className="max-w-6xl mx-auto">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold text-gray-100">Memory Store</h2>
              <button
                onClick={clearMemory}
                className="flex items-center space-x-2 bg-red-600 hover:bg-red-700 rounded-lg px-4 py-2 transition-colors"
              >
                <Trash2 className="w-4 h-4" />
                <span>Clear Memory</span>
              </button>
            </div>
            <div className="grid gap-4">
              {memories.map((memory, idx) => (
                <div key={idx} className="bg-gray-900/50 border border-gray-800 rounded-lg p-4">
                  <div className="flex justify-between items-start mb-2">
                    <span className="text-xs text-purple-400">Memory #{memory.id}</span>
                    <span className="text-xs text-gray-500">
                      {new Date(memory.timestamp).toLocaleString()}
                    </span>
                  </div>
                  <div className="space-y-2">
                    <div>
                      <span className="text-sm text-gray-400">User: </span>
                      <span className="text-gray-200">{memory.user_message}</span>
                    </div>
                    <div>
                      <span className="text-sm text-gray-400">Agent: </span>
                      <span className="text-gray-200">{memory.agent_response}</span>
                    </div>
                  </div>
                </div>
              ))}
              {memories.length === 0 && (
                <div className="text-center text-gray-500 py-20">
                  <Database className="w-16 h-16 mx-auto mb-4 text-gray-700" />
                  <p>No memories stored yet</p>
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === 'learning' && (
          <div className="max-w-6xl mx-auto">
            <h2 className="text-2xl font-bold text-gray-100 mb-6">Learning Insights</h2>
            <div className="grid gap-4">
              {insights.map((insight, idx) => (
                <div key={idx} className="bg-gray-900/50 border border-gray-800 rounded-lg p-4">
                  <div className="flex justify-between items-start mb-2">
                    <span className="text-xs px-2 py-1 bg-blue-600/20 text-blue-400 rounded">
                      {insight.category}
                    </span>
                    <span className="text-xs text-gray-500">
                      Confidence: {(insight.confidence * 100).toFixed(0)}%
                    </span>
                  </div>
                  <p className="text-gray-200 mt-2">{insight.insight}</p>
                  <span className="text-xs text-gray-500 mt-2 block">
                    {new Date(insight.timestamp).toLocaleString()}
                  </span>
                </div>
              ))}
              {insights.length === 0 && (
                <div className="text-center text-gray-500 py-20">
                  <TrendingUp className="w-16 h-16 mx-auto mb-4 text-gray-700" />
                  <p>No learning insights yet</p>
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === 'tools' && (
          <div className="max-w-6xl mx-auto">
            <h2 className="text-2xl font-bold text-gray-100 mb-6">Available Tools</h2>
            <div className="grid md:grid-cols-2 gap-4">
              {tools.map((tool, idx) => (
                <div key={idx} className="bg-gray-900/50 border border-gray-800 rounded-lg p-4">
                  <h3 className="text-lg font-semibold text-purple-400 mb-2">{tool.name}</h3>
                  <p className="text-gray-400 text-sm mb-3">{tool.description}</p>
                  <div className="space-y-1 text-xs text-gray-500">
                    <div>Total Calls: {tool.usage.total_calls}</div>
                    <div>Successful: {tool.usage.successful_calls}</div>
                    <div>Failed: {tool.usage.failed_calls}</div>
                  </div>
                </div>
              ))}
              {tools.length === 0 && (
                <div className="col-span-2 text-center text-gray-500 py-20">
                  <Wrench className="w-16 h-16 mx-auto mb-4 text-gray-700" />
                  <p>No tools available</p>
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === 'analytics' && analytics && (
          <div className="max-w-6xl mx-auto">
            <h2 className="text-2xl font-bold text-gray-100 mb-6">System Analytics</h2>
            <div className="grid md:grid-cols-3 gap-4 mb-6">
              <div className="bg-gradient-to-br from-purple-600/20 to-purple-800/20 border border-purple-700/30 rounded-lg p-6">
                <Database className="w-8 h-8 text-purple-400 mb-2" />
                <div className="text-3xl font-bold text-white mb-1">
                  {analytics.memory?.total_memories || 0}
                </div>
                <div className="text-gray-400 text-sm">Total Memories</div>
              </div>
              <div className="bg-gradient-to-br from-blue-600/20 to-blue-800/20 border border-blue-700/30 rounded-lg p-6">
                <TrendingUp className="w-8 h-8 text-blue-400 mb-2" />
                <div className="text-3xl font-bold text-white mb-1">
                  {analytics.learning?.insights_learned || 0}
                </div>
                <div className="text-gray-400 text-sm">Learning Insights</div>
              </div>
              <div className="bg-gradient-to-br from-green-600/20 to-green-800/20 border border-green-700/30 rounded-lg p-6">
                <Wrench className="w-8 h-8 text-green-400 mb-2" />
                <div className="text-3xl font-bold text-white mb-1">
                  {analytics.tools?.total || 0}
                </div>
                <div className="text-gray-400 text-sm">Available Tools</div>
              </div>
            </div>
            <div className="bg-gray-900/50 border border-gray-800 rounded-lg p-6">
              <h3 className="text-lg font-semibold text-gray-100 mb-4">Performance Metrics</h3>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-400">Avg Context Usage:</span>
                  <span className="text-gray-200">
                    {analytics.learning?.avg_context_usage?.toFixed(2) || 0}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Total Interactions:</span>
                  <span className="text-gray-200">
                    {analytics.learning?.total_interactions || 0}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Patterns Discovered:</span>
                  <span className="text-gray-200">
                    {analytics.learning?.patterns_discovered || 0}
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
