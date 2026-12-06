import React, { useState, useRef, useEffect, useCallback } from 'react'
import { MoveHorizontal, Eye, Sparkles } from 'lucide-react'

export function ImageCompareSlider({
  originalSrc,
  overlaySrc,
  originalLabel = 'Patient Fundus',
  overlayLabel = 'Grad-CAM++ Attention',
  height = 460
}) {
  const [sliderPosition, setSliderPosition] = useState(50)
  const [isDragging, setIsDragging] = useState(false)
  const [containerWidth, setContainerWidth] = useState(null)
  const containerRef = useRef(null)

  useEffect(() => {
    const el = containerRef.current
    if (!el) return
    const updateWidth = () => setContainerWidth(el.clientWidth)
    updateWidth()
    const observer = new ResizeObserver(updateWidth)
    observer.observe(el)
    return () => observer.disconnect()
  }, [])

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
    <div className="relative rounded-2xl overflow-hidden select-none bg-black/95 border border-white/10 shadow-2xl">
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
            style={{ width: containerWidth ? `${containerWidth}px` : '100%', maxWidth: 'none' }}
          />
        </div>

        {/* Divider Curtain Bar */}
        <div
          className="absolute top-0 bottom-0 w-[2px] pointer-events-none"
          style={{
            left: `${sliderPosition}%`,
            background: 'linear-gradient(180deg, #ff7a00 0%, #ec4899 50%, #a855f7 100%)',
            boxShadow: '0 0 16px rgba(255, 122, 0, 0.8), 0 0 10px rgba(168, 85, 247, 0.9)'
          }}
        >
          {/* Circular Handle */}
          <div
            className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-10 h-10 rounded-full flex items-center justify-center cursor-grab active:cursor-grabbing pointer-events-auto"
            style={{
              background: 'linear-gradient(135deg, #ff7a00, #a855f7)',
              boxShadow: '0 0 25px rgba(255, 122, 0, 0.8), 0 0 12px rgba(168, 85, 247, 0.8)',
              border: '2px solid #ffffff'
            }}
          >
            <MoveHorizontal size={18} className="text-white drop-shadow" />
          </div>
        </div>

        {/* Top Badges */}
        <div className="absolute top-4 left-4 bg-black/85 backdrop-blur-md px-3.5 py-1.5 rounded-full text-xs font-semibold text-orange-400 border border-orange-500/30 flex items-center gap-1.5 shadow-lg">
          <Eye size={13} /> {originalLabel}
        </div>
        <div className="absolute top-4 right-4 bg-black/85 backdrop-blur-md px-3.5 py-1.5 rounded-full text-xs font-semibold text-purple-300 border border-purple-500/30 flex items-center gap-1.5 shadow-lg">
          <Sparkles size={13} className="text-purple-400" /> {overlayLabel}
        </div>

        {/* Bottom Percentage */}
        <div className="absolute bottom-4 left-1/2 -translate-x-1/2 bg-black/80 backdrop-blur-md px-4 py-1 rounded-full text-[11px] text-gray-300 border border-white/10 font-mono tracking-wider">
          Split: {Math.round(sliderPosition)}% / {100 - Math.round(sliderPosition)}%
        </div>
      </div>
    </div>
  )
}
