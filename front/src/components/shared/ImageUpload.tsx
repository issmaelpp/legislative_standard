import { useState, useRef, type ChangeEvent } from 'react'
import { Upload, X } from 'lucide-react'
import { toast } from 'sonner'
import api from '@/lib/api'

interface ImageUploadProps {
  label: string
  value: string
  onChange: (url: string) => void
  disabled?: boolean
  error?: string
}

const MAX_SIZE = 5 * 1024 * 1024

export default function ImageUpload({
  label,
  value,
  onChange,
  disabled = false,
  error,
}: ImageUploadProps) {
  const [uploading, setUploading] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  async function handleFileChange(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (!file) return

    if (file.size > MAX_SIZE) {
      toast.error('La imagen no debe superar los 5 MB')
      return
    }

    const fd = new FormData()
    fd.append('file', file)

    setUploading(true)
    try {
      const res = await api.post<{ url: string }>('/upload/', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      onChange(res.data.url)
      toast.success('Imagen subida correctamente')
    } catch {
      toast.error('Error al subir la imagen')
    } finally {
      setUploading(false)
      if (fileInputRef.current) fileInputRef.current.value = ''
    }
  }

  const borderClass = error ? 'border-red-400' : 'border-gray-300'

  return (
    <div>
      <label className="block text-sm font-medium text-gray-700">{label}</label>

      {value ? (
        <div className={`mt-1 flex items-start gap-3 rounded-md border ${borderClass} p-3`}>
          <img
            src={value}
            alt="Vista previa"
            className="h-20 w-20 rounded-md border border-gray-200 object-cover"
            onError={(e) => {
              (e.target as HTMLImageElement).style.display = 'none'
            }}
          />
          <div className="flex flex-col gap-1">
            <p className="text-xs text-gray-500 max-w-[200px] truncate">{value}</p>
            <div className="flex gap-2">
              <button
                type="button"
                disabled={disabled}
                onClick={() => fileInputRef.current?.click()}
                className="text-xs font-medium text-blue-600 hover:text-blue-800 disabled:opacity-50"
              >
                Cambiar
              </button>
              <button
                type="button"
                disabled={disabled}
                onClick={() => onChange('')}
                className="text-xs font-medium text-red-600 hover:text-red-800 disabled:opacity-50"
              >
                <X className="inline h-3 w-3 mr-0.5" />
                Eliminar
              </button>
            </div>
          </div>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/jpeg,image/png,image/gif,image/webp,image/svg+xml"
            onChange={handleFileChange}
            className="hidden"
          />
        </div>
      ) : (
        <div className="mt-1">
          <button
            type="button"
            disabled={disabled || uploading}
            onClick={() => fileInputRef.current?.click()}
            className={`flex w-full items-center justify-center gap-2 rounded-md border-2 border-dashed ${borderClass} px-4 py-6 text-sm text-gray-500 hover:border-gray-400 hover:text-gray-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors`}
          >
            {uploading ? (
              <>
                <div className="h-4 w-4 animate-spin rounded-full border-2 border-gray-300 border-t-gray-600" />
                Subiendo...
              </>
            ) : (
              <>
                <Upload className="h-4 w-4" />
                Seleccionar imagen (JPG, PNG, GIF, WebP - max 5 MB)
              </>
            )}
          </button>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/jpeg,image/png,image/gif,image/webp,image/svg+xml"
            onChange={handleFileChange}
            className="hidden"
          />
        </div>
      )}

      {error && <p className="mt-1 text-xs text-red-600">{error}</p>}
    </div>
  )
}
