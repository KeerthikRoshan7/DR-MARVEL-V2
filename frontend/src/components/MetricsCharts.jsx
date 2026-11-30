import React from 'react'

const LESION_CONFIG = [
  { key: 'MA', label: 'Microaneurysms (MA)', color: '#ff7a00', desc: 'Focal capillary outpouchings' },
  { key: 'HE', label: 'Hemorrhages (HE)', color: '#ef4444', desc: 'Blot / flame retinal bleeds' },
  { key: 'EX', label: 'Hard Exudates (EX)', color: '#f59e0b', desc: 'Lipid / lipoprotein leakage' },
  { key: 'CWS', label: 'Cotton Wool Spots (CWS)', color: '#c084fc', desc: 'Nerve fiber layer infarcts' },
  { key: 'NV', label: 'Neovascularization (NV)', color: '#a855f7', desc: 'Proliferative new vessels' },
  { key: 'VT', label: 'Venous Tortuosity (VT)', color: '#06b6d4', desc: 'Vascular caliber irregularity' },
]

export function LesionBurdenChart({ burden = {}, activeLesion = null, onSelectLesion = null }) {
  const maxValue = Math.max(1, ...Object.values(burden))

  return (
    <div className="space-y-3">
      {LESION_CONFIG.map((item) => {
        const value = burden[item.key] ?? burden[item.key.toLowerCase()] ?? 0
        const percentage = Math.min(100, Math.round((value / Math.max(maxValue, 30)) * 100))
        const isSelected = activeLesion === item.key

        return (
          <div
            key={item.key}
            onClick={() => onSelectLesion && onSelectLesion(item.key)}
            className={`p-2.5 rounded-xl transition-all cursor-pointer border ${
              isSelected
                ? 'bg-purple-950/40 border-purple-500/60 shadow-lg shadow-purple-500/10'
                : 'bg-white/[0.02] border-white/5 hover:border-white/20 hover:bg-white/[0.04]'
            }`}
          >
            <div className="flex justify-between items-center text-xs mb-1">
              <span className="font-medium text-gray-200 flex items-center gap-1.5">
                <span
                  className="w-2.5 h-2.5 rounded-full"
                  style={{ backgroundColor: item.color }}
                />
                {item.label}
              </span>
              <span className="font-mono font-bold text-gray-100">
                {typeof value === 'number' ? value.toFixed(1) : value}
              </span>
            </div>
            {/* Progress Track */}
            <div className="w-full bg-black/60 rounded-full h-2 overflow-hidden border border-white/5">
              <div
                className="h-full rounded-full transition-all duration-700 ease-out"
                style={{
                  width: `${Math.max(4, percentage)}%`,
                  background: `linear-gradient(90deg, ${item.color} 0%, #a855f7 100%)`,
                  boxShadow: isSelected ? `0 0 10px ${item.color}` : 'none'
                }}
              />
            </div>
            <div className="text-[10px] text-gray-400 mt-1 flex justify-between">
              <span>{item.desc}</span>
              {isSelected && <span className="text-purple-400 font-semibold">Active CAM Heatmap</span>}
            </div>
          </div>
        )
      })}
    </div>
  )
}

const SEVERITY_COLORS = {
  'No DR': '#10b981',
  'Mild NPDR': '#38bdf8',
  'Moderate NPDR': '#f59e0b',
  'Severe NPDR': '#ff7a00',
  'PDR': '#ef4444'
}

export function SeverityProbsChart({ probs = {} }) {
  return (
    <div className="space-y-2.5">
      {Object.entries(probs).map(([label, prob]) => {
        const percent = Math.round(prob * 100)
        const color = SEVERITY_COLORS[label] || '#a855f7'
        const isHighest = percent === Math.max(...Object.values(probs).map(p => Math.round(p * 100)))

        return (
          <div
            key={label}
            className={`p-2.5 rounded-xl border transition-all ${
              isHighest
                ? 'bg-gradient-to-r from-orange-950/30 to-purple-950/30 border-orange-500/50 shadow-md shadow-orange-500/10'
                : 'bg-white/[0.02] border-white/5'
            }`}
          >
            <div className="flex justify-between items-center text-xs mb-1">
              <span className={`font-medium ${isHighest ? 'text-orange-300 font-bold' : 'text-gray-300'}`}>
                {label}
              </span>
              <span className="font-mono text-xs font-bold text-gray-100">{percent}%</span>
            </div>
            <div className="w-full bg-black/60 rounded-full h-2.5 overflow-hidden border border-white/5">
              <div
                className="h-full rounded-full transition-all duration-800"
                style={{
                  width: `${percent}%`,
                  background: isHighest
                    ? 'linear-gradient(90deg, #ff7a00, #ec4899, #a855f7)'
                    : color
                }}
              />
            </div>
          </div>
        )
      })}
    </div>
  )
}
