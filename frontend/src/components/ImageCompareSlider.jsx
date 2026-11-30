import React, { useState, useRef, useEffect, useCallback } from 'react'
import { MoveHorizontal, Eye, Maximize2 } from 'lucide-react'

export function ImageCompareSlider({
  originalSrc,
  overlaySrc,
  originalLabel = 'Retinal Fundus (Original)',
  overlayLabel = 'Grad-CAM++ Lesion Heatmap',
  height = 420
}) {
  const [sliderPosition, setSliderPosition] = useState(50)
  const [isDragging, setIsDragging] = useState(false)
  const containerRef = useRef(null)

  const handleMove = useCallback((clientX) => {
    if (!containerRef.current) return
    const rect = containerRef.current.getBoundingClientRect()
    const x = clientX - rect.left
    const percent = Math.max(0, Math.min(100, (x / rect.width) * 100))
    setSliderPosition(percent)
  }, [])

  const handleTouchMove = (e) => {
    if (!isDragging) return
    handleMove(e.touches[0].clientX)
  }

  const handleMouseMove = (e) => {
    if (!isDragging) return
    handleMove(e.clientX)
  }

  const handleMouseUp = () => setIsDragging(false)

  useEffect(() => {
    if (isDragging) {
      window.addEventListener('mouseup', handleMouseUp)
      window.addEventListener('mousemove', handleMouseMove)
      window.addEventListener('touchend', handleMouseUp)
      window.addEventListener('touchmove', handleTouchMove)
    }
    return () => {
      window.removeEventListener('mouseup', handleMouseUp)
      window.removeEventListener('mousemove', handleMouseMove)
      window.removeEventListener('touchend', handleMouseUp)
      window.removeEventListener('touchmove', handleTouchMove)
    }
  }, [isDragging])

  return (
    <div className="relative rounded-2xl overflow-hidden border border-white/10 select-none shadow-2xl bg-black/90">
      <div
        ref={containerRef}
        className="relative w-full overflow-hidden cursor-ew-resize"
        style={{ height: `${height}px` }}
        onMouseDown={(e) => {
          setIsDragging(true)
          handleMove(e.clientX)
        }}
        onTouchStart={(e) => {
          setIsDragging(true)
          handleMove(e.touches[0].clientX)
        }}
      >
        {/* Layer 1: Heatmap (Underneath) */}
        <img
          src={overlaySrc || originalSrc}
          alt={overlayLabel}
          className="absolute inset-0 w-full h-full object-contain pointer-events-none select-none"
        />

        {/* Layer 2: Original (Clipped on top) */}
        <div
          className="absolute inset-0 overflow-hidden pointer-events-none"
          style={{ width: `${sliderPosition}%` }}
        >
          <img
            src={originalSrc}
            alt={originalLabel}
            className="absolute inset-0 w-full h-full object-contain pointer-events-none select-none"
            style={{ width: containerRef.current ? `${containerRef.current.clientWidth}px` : '100%', maxWidth: 'none' }}
          />
        </div>

        {/* Divider Bar (Orange-to-Purple) */}
        <div
          className="absolute top-0 bottom-0 w-1 pointer-events-none"
          style={{
            left: `${sliderPosition}%`,
            background: 'linear-gradient(180deg, #ff7a00 0%, #ec4899 50%, #a855f7 100%)',
            boxShadow: '0 0 16px rgba(255, 122, 0, 0.8), 0 0 8px rgba(168, 85, 247, 0.9)'
          }}
        >
          {/* Draggable Handle Button */}
          <div
            className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-9 h-9 rounded-full flex items-center justify-center cursor-grab active:cursor-grabbing pointer-events-auto"
            style={{
              background: 'linear-gradient(135deg, #ff7a00, #a855f7)',
              boxShadow: '0 0 20px rgba(255, 122, 0, 0.9), 0 0 10px rgba(168, 85, 247, 0.8)',
              border: '2px solid #ffffff'
            }}
          >
            <MoveHorizontal size={18} className="text-white drop-shadow" />
          </div>
        </div>

        {/* Labels */}
        <div className="absolute top-3 left-3 bg-black/80 backdrop-blur-md px-3 py-1 rounded-full text-xs font-semibold text-orange-400 border border-orange-500/30 flex items-center gap-1.5 shadow-md">
          <Eye size={12} /> {originalLabel}
        </div>
        <div className="absolute top-3 right-3 bg-black/80 backdrop-blur-md px-3 py-1 rounded-full text-xs font-semibold text-purple-400 border border-purple-500/30 flex items-center gap-1.5 shadow-md">
          <span className="w-2 h-2 rounded-full bg-purple-400 animate-pulse"></span> {overlayLabel}
        </div>

        {/* Bottom Percentage Pill */}
        <div className="absolute bottom-3 left-1/2 -translate-x-1/2 bg-black/70 backdrop-blur-sm px-3 py-0.5 rounded-full text-[10px] text-gray-400 border border-white/10 font-mono">
          Split: {Math.round(sliderPosition)}% / {100 - Math.round(sliderPosition)}%
        </div>
      </div>
    </div>
  )
}
