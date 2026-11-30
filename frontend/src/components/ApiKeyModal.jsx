import React, { useState } from 'react'
import { Key, CheckCircle, AlertTriangle, ExternalLink, X, Shield, Sparkles } from 'lucide-react'

export function ApiKeyModal({ isOpen, onClose, currentKey, onSaveKey }) {
  const [keyInput, setKeyInput] = useState(currentKey || '')
  const [verifying, setVerifying] = useState(false)
  const [testResult, setTestResult] = useState(null)

  if (!isOpen) return null

  const handleTestKey = async () => {
    if (!keyInput.trim()) {
      setTestResult({ success: false, message: 'Please enter a valid key first.' })
      return
    }
    setVerifying(true)
    setTestResult(null)
    try {
      const res = await fetch('/api/verify-key', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ groq_api_key: keyInput.trim() })
      })
      const data = await res.json()
      if (data.valid) {
        setTestResult({ success: true, message: 'Groq API Key verified successfully!' })
      } else {
        setTestResult({ success: false, message: data.error || 'Key verification failed.' })
      }
    } catch (err) {
      setTestResult({ success: false, message: 'Unable to reach backend verify service.' })
    } finally {
      setVerifying(false)
    }
  }

  const handleSave = () => {
    onSaveKey(keyInput.trim())
    onClose()
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md">
      <div className="relative w-full max-w-md bg-[#101321] border border-orange-500/40 rounded-2xl shadow-2xl p-6 text-gray-200">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-gray-400 hover:text-white p-1 rounded-lg hover:bg-white/5 transition"
        >
          <X size={18} />
        </button>

        <div className="flex items-center gap-3 mb-4">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-orange-500 to-purple-600 flex items-center justify-center shadow-lg shadow-orange-500/20">
            <Key size={20} className="text-white" />
          </div>
          <div>
            <h3 className="text-base font-bold text-white font-heading">AI Reasoning Configuration</h3>
            <p className="text-xs text-gray-400">Groq API Key (Llama 3.3 70B Versatile)</p>
          </div>
        </div>

        <p className="text-xs text-gray-300 leading-relaxed mb-4">
          DR-MARVEL V2 uses <strong>Llama-3.3-70b-versatile</strong> on Groq for sub-second agentic reasoning. If you have a key, paste it here. If omitted, the system seamlessly uses built-in <strong>guideline-anchored clinical decision reasoning</strong>.
        </p>

        <div className="space-y-3 mb-5">
          <label className="text-xs font-semibold text-orange-400 block">
            Groq API Key (gsk_...)
          </label>
          <input
            type="password"
            value={keyInput}
            onChange={(e) => setKeyInput(e.target.value)}
            placeholder="gsk_xxxxxxxxxxxxxxxxxxxxxxxx..."
            className="w-full px-3.5 py-2.5 bg-black/60 border border-white/10 rounded-xl text-xs text-gray-100 placeholder-gray-600 focus:outline-none focus:border-orange-500 focus:ring-1 focus:ring-orange-500 font-mono"
          />

          <div className="flex gap-2">
            <button
              type="button"
              onClick={handleTestKey}
              disabled={verifying}
              className="flex-1 py-2 px-3 rounded-xl bg-purple-950/40 border border-purple-500/40 text-purple-300 text-xs font-medium hover:bg-purple-900/40 transition flex items-center justify-center gap-1.5"
            >
              <Sparkles size={13} /> {verifying ? 'Verifying...' : 'Test Key'}
            </button>
            <a
              href="https://console.groq.com/keys"
              target="_blank"
              rel="noreferrer"
              className="py-2 px-3 rounded-xl bg-white/5 border border-white/10 text-gray-300 text-xs font-medium hover:bg-white/10 transition flex items-center gap-1"
            >
              Get Free Key <ExternalLink size={12} />
            </a>
          </div>

          {testResult && (
            <div
              className={`p-2.5 rounded-xl text-xs flex items-center gap-2 border ${
                testResult.success
                  ? 'bg-emerald-950/30 border-emerald-500/40 text-emerald-300'
                  : 'bg-red-950/30 border-red-500/40 text-red-300'
              }`}
            >
              {testResult.success ? <CheckCircle size={14} /> : <AlertTriangle size={14} />}
              <span>{testResult.message}</span>
            </div>
          )}
        </div>

        <div className="flex gap-2.5">
          <button
            type="button"
            onClick={onClose}
            className="flex-1 py-2.5 rounded-xl border border-white/10 text-gray-300 text-xs font-medium hover:bg-white/5 transition"
          >
            Cancel
          </button>
          <button
            type="button"
            onClick={handleSave}
            className="flex-1 py-2.5 rounded-xl btn-primary-gradient text-white text-xs font-semibold"
          >
            Save & Connect
          </button>
        </div>
      </div>
    </div>
  )
}
