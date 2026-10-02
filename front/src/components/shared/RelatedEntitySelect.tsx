import { useState, useRef, useEffect } from 'react'
import { useEntitySearch } from '@/hooks/useEntitySearch'

interface RelatedEntitySelectProps {
  entityType: string
  value: string | null | undefined
  onChange: (value: string) => void
  placeholder?: string
  required?: boolean
  className?: string
  error?: string
  disabled?: boolean
}

export default function RelatedEntitySelect({
  entityType,
  value,
  onChange,
  placeholder = 'Buscar...',
  required,
  className = '',
  error,
  disabled = false,
}: RelatedEntitySelectProps) {
  const [isOpen, setIsOpen] = useState(false)
  const { options, loading, searchOptions } = useEntitySearch(entityType)
  const cache = useRef(new Map<string, string>())

  const [inputValue, setInputValue] = useState(() => {
    if (!value) return ''
    return cache.current.get(value) || ''
  })

  useEffect(() => {
    if (value) {
      const cached = cache.current.get(value)
      if (cached) {
        setInputValue(cached)
      }
    }
  }, [value])
  const containerRef = useRef<HTMLDivElement>(null)
  const [selectedIndex, setSelectedIndex] = useState(-1)

  useEffect(() => {
    function handleClickOutside(e: MouseEvent) {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setIsOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  function handleInputChange(val: string) {
    setInputValue(val)
    searchOptions(val)
    setIsOpen(true)
    setSelectedIndex(-1)
    if (!val) {
      onChange('')
    }
  }

  function handleSelect(optValue: string, optLabel: string) {
    cache.current.set(optValue, optLabel)
    onChange(optValue)
    setInputValue(optLabel)
    setIsOpen(false)
    setSelectedIndex(-1)
  }

  function handleKeyDown(e: React.KeyboardEvent) {
    if (!isOpen || options.length === 0) return
    if (e.key === 'ArrowDown') {
      e.preventDefault()
      setSelectedIndex((prev) => (prev < options.length - 1 ? prev + 1 : 0))
    } else if (e.key === 'ArrowUp') {
      e.preventDefault()
      setSelectedIndex((prev) => (prev > 0 ? prev - 1 : options.length - 1))
    } else if (e.key === 'Enter' && selectedIndex >= 0) {
      e.preventDefault()
      handleSelect(options[selectedIndex].value, options[selectedIndex].label)
    } else if (e.key === 'Escape') {
      setIsOpen(false)
    }
  }

  return (
    <div ref={containerRef} className={`relative ${className}`}>
      <input
        type="text"
        value={inputValue}
        onChange={(e) => handleInputChange(e.target.value)}
        onFocus={() => { if (options.length > 0) setIsOpen(true) }}
        onKeyDown={handleKeyDown}
        placeholder={placeholder}
        required={required}
        disabled={disabled}
        className={`mt-1 block w-full rounded-md border px-3 py-2 text-sm shadow-sm focus:outline-none focus:ring-1 ${
          error
            ? 'border-red-400 focus:border-red-500 focus:ring-red-500'
            : 'border-gray-300 focus:border-gray-500 focus:ring-gray-500'
        } ${disabled ? 'bg-gray-100 text-gray-500 cursor-not-allowed' : ''}`}
      />
      {isOpen && (
        <div className="absolute z-50 mt-1 max-h-48 w-full overflow-auto rounded-md border border-gray-200 bg-white shadow-lg">
          {loading && (
            <div className="px-3 py-2 text-sm text-gray-400">Buscando...</div>
          )}
          {!loading && options.length === 0 && inputValue.length > 0 && (
            <div className="px-3 py-2 text-sm text-gray-400">Sin resultados</div>
          )}
          {options.map((opt, i) => (
            <button
              key={opt.value}
              type="button"
              onClick={() => handleSelect(opt.value, opt.label)}
              className={`w-full px-3 py-2 text-left text-sm transition-colors ${
                i === selectedIndex
                  ? 'bg-gray-100 text-gray-900'
                  : 'text-gray-700 hover:bg-gray-50'
              }`}
            >
              {opt.label}
            </button>
          ))}
        </div>
      )}
      {error && <p className="mt-1 text-sm text-red-600">{error}</p>}
    </div>
  )
}
