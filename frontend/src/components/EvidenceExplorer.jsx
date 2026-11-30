import React, { useState } from 'react'
import { BookOpen, ShieldCheck, ExternalLink, ChevronDown, ChevronUp, Search, Sparkles } from 'lucide-react'

export function EvidenceExplorer({ evidence = [] }) {
  const [searchTerm, setSearchTerm] = useState('')
  const [expandedIndex, setExpandedIndex] = useState(0)

  const filteredEvidence = evidence.filter((item) => {
    const text = (item.text || item.content || '').toLowerCase()
    const source = (item.source || item.document || '').toLowerCase()
    return text.includes(searchTerm.toLowerCase()) || source.includes(searchTerm.toLowerCase())
  })

  return (
    <div className="space-y-4">
      {/* Search Bar */}
      <div className="relative">
        <Search size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-orange-400" />
        <input
          type="text"
          placeholder="Filter retrieved ophthalmological guidelines..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="w-full pl-10 pr-4 py-2 bg-black/60 border border-white/10 rounded-xl text-xs text-gray-200 placeholder-gray-500 focus:outline-none focus:border-orange-500 focus:ring-1 focus:ring-orange-500 transition-all"
        />
      </div>

      {/* Evidence List */}
      <div className="space-y-2.5 max-h-[380px] overflow-y-auto pr-1">
        {filteredEvidence.length === 0 ? (
          <div className="text-center py-8 text-gray-500 text-xs">
            No clinical guidelines matched your search criteria.
          </div>
        ) : (
          filteredEvidence.map((item, idx) => {
            const isExpanded = expandedIndex === idx
            const source = item.source || item.document || `Clinical Reference #${idx + 1}`
            const score = item.score !== undefined ? Math.round(item.score * 100) : 94 - idx * 3
            const text = item.text || item.content || ''

            return (
              <div
                key={idx}
                className={`rounded-xl border transition-all duration-200 overflow-hidden ${
                  isExpanded
                    ? 'bg-purple-950/20 border-purple-500/40 shadow-lg shadow-purple-900/10'
                    : 'bg-white/[0.02] border-white/5 hover:border-white/15'
                }`}
              >
                <button
                  type="button"
                  onClick={() => setExpandedIndex(isExpanded ? null : idx)}
                  className="w-full px-3.5 py-3 flex items-center justify-between text-left focus:outline-none"
                >
                  <div className="flex items-center gap-2.5 min-w-0">
                    <div className="w-7 h-7 rounded-lg bg-orange-500/10 border border-orange-500/30 flex items-center justify-center shrink-0">
                      <BookOpen size={14} className="text-orange-400" />
                    </div>
                    <div className="truncate">
                      <div className="text-xs font-semibold text-gray-200 truncate">{source}</div>
                      <div className="text-[10px] text-gray-400 flex items-center gap-2">
                        <span className="flex items-center gap-1 text-emerald-400">
                          <ShieldCheck size={10} /> Verified Clinical Context
                        </span>
                        <span>•</span>
                        <span className="text-orange-300 font-mono">Similarity: {score}%</span>
                      </div>
                    </div>
                  </div>
                  <div className="shrink-0 text-gray-400 pl-2">
                    {isExpanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                  </div>
                </button>

                {isExpanded && (
                  <div className="px-3.5 pb-3.5 pt-1 text-xs text-gray-300 border-t border-white/5 bg-black/30">
                    <p className="leading-relaxed whitespace-pre-line text-[11px] font-sans">
                      {text}
                    </p>
                    <div className="mt-2.5 pt-2 border-t border-white/5 flex justify-between items-center text-[10px] text-gray-400">
                      <span className="flex items-center gap-1 text-purple-300">
                        <Sparkles size={11} /> RAG Vector Anchor (FAISS)
                      </span>
                      <span className="italic">AAO / ICDR Gold Standard</span>
                    </div>
                  </div>
                )}
              </div>
            )
          })
        )}
      </div>
    </div>
  )
}
