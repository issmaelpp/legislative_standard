import { clsx, type ClassValue } from 'clsx'

export function cn(...inputs: ClassValue[]) {
  return clsx(inputs)
}

export function formatDate(dateStr: string | null | undefined): string {
  if (!dateStr) return '-'
  try {
    return new Date(dateStr).toLocaleDateString('es-AR', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    })
  } catch {
    return dateStr
  }
}

export function getRoleBadge(role: string): { label: string; className: string } {
  const map: Record<string, { label: string; className: string }> = {
    administrador: { label: 'Administrador', className: 'bg-purple-100 text-purple-800' },
    legislador: { label: 'Legislador', className: 'bg-blue-100 text-blue-800' },
    editor: { label: 'Editor', className: 'bg-green-100 text-green-800' },
    ciudadano: { label: 'Ciudadano', className: 'bg-gray-100 text-gray-800' },
  }
  return map[role] || { label: role, className: 'bg-gray-100 text-gray-800' }
}
