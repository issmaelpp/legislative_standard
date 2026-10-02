import type React from 'react'

interface SelectOption {
  value: string
  label: string
}

interface FieldProps {
  label: string
  value: string | null | undefined
  onChange: (value: string) => void
  type?: string
  required?: boolean
  placeholder?: string
  textarea?: boolean
  rows?: number
  error?: string
  disabled?: boolean
  maxLength?: number
  options?: SelectOption[]
}

export default function Field({
  label,
  value,
  onChange,
  type = 'text',
  required,
  placeholder,
  textarea,
  rows = 3,
  error,
  disabled,
  maxLength,
  options,
}: FieldProps) {
  const safeValue = value ?? ''

  const baseClasses =
    'mt-1 block w-full rounded-md border px-3 py-2 text-sm shadow-sm focus:outline-none focus:ring-1'
  const normalClasses = 'border-gray-300 focus:border-gray-500 focus:ring-gray-500'
  const errorClasses = 'border-red-400 focus:border-red-500 focus:ring-red-500'
  const disabledClasses = 'bg-gray-100 text-gray-500 cursor-not-allowed'

  const controlClasses = [
    baseClasses,
    error ? errorClasses : normalClasses,
    disabled ? disabledClasses : '',
  ].join(' ')

  const labelElement = (
    <label className="block text-sm font-medium text-gray-700">
      {label}
      {required && <span className="ml-0.5 text-red-500">*</span>}
    </label>
  )

  let controlElement: React.ReactElement

  if (options) {
    controlElement = (
      <select
        value={safeValue}
        onChange={(e) => onChange(e.target.value)}
        required={required}
        disabled={disabled}
        className={controlClasses}
      >
        <option value="">{placeholder || 'Seleccionar...'}</option>
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    )
  } else if (textarea) {
    controlElement = (
      <textarea
        value={safeValue}
        onChange={(e) => onChange(e.target.value)}
        required={required}
        placeholder={placeholder}
        disabled={disabled}
        maxLength={maxLength}
        rows={rows}
        className={controlClasses}
      />
    )
  } else {
    controlElement = (
      <input
        type={type}
        value={safeValue}
        onChange={(e) => onChange(e.target.value)}
        required={required}
        placeholder={placeholder}
        disabled={disabled}
        maxLength={maxLength}
        className={controlClasses}
      />
    )
  }

  return (
    <div>
      {labelElement}
      {controlElement}
      {error && <p className="mt-1 text-sm text-red-600">{error}</p>}
    </div>
  )
}
