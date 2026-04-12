'use client'

import { useEffect } from 'react'

const hiddenPosition = '-999px'

export function InteractiveDotField() {
  useEffect(() => {
    const root = document.documentElement
    let frame = 0

    const setPointer = (x: string, y: string) => {
      root.style.setProperty('--dot-pointer-x', x)
      root.style.setProperty('--dot-pointer-y', y)
    }

    setPointer(hiddenPosition, hiddenPosition)

    const handleMove = (event: MouseEvent) => {
      if (frame) {
        cancelAnimationFrame(frame)
      }

      frame = requestAnimationFrame(() => {
        setPointer(`${event.clientX}px`, `${event.clientY}px`)
      })
    }

    const handleLeave = () => {
      if (frame) {
        cancelAnimationFrame(frame)
      }

      frame = requestAnimationFrame(() => {
        setPointer(hiddenPosition, hiddenPosition)
      })
    }

    window.addEventListener('mousemove', handleMove, { passive: true })
    window.addEventListener('mouseout', handleLeave)

    return () => {
      if (frame) {
        cancelAnimationFrame(frame)
      }
      window.removeEventListener('mousemove', handleMove)
      window.removeEventListener('mouseout', handleLeave)
      setPointer(hiddenPosition, hiddenPosition)
    }
  }, [])

  return (
    <div aria-hidden="true" className="interactive-dot-field">
      <div className="interactive-dot-layer interactive-dot-layer-soft" />
      <div className="interactive-dot-layer interactive-dot-layer-focus" />
    </div>
  )
}
