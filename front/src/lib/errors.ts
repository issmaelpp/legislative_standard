export interface AppError {
  status: number
  detail: string
  code?: string
  fieldErrors?: Array<{ field: string; message: string }>
  isNetworkError: boolean
  isValidationError: boolean
  isServerError: boolean
  isAuthError: boolean
}

export interface AxiosErrorLike {
  response?: { status: number; data?: { detail?: string | Array<{ loc: string[]; msg: string; type: string }> } }
  code?: string
  userMessage?: string
  message?: string
}

export function parseApiError(error: unknown): AppError {
  const e = error as AxiosErrorLike

  if (e?.code === 'ERR_NETWORK' || e?.code === 'ECONNREFUSED' || !e?.response) {
    return {
      status: 0,
      detail: 'Error de conexion. Verifique su red e intente nuevamente.',
      isNetworkError: true,
      isValidationError: false,
      isServerError: false,
      isAuthError: false,
    }
  }

  const status = e.response?.status ?? 500
  const rawDetail = e.response?.data?.detail

  let detail = ''
  const fieldErrors: Array<{ field: string; message: string }> = []

  if (typeof rawDetail === 'string') {
    detail = rawDetail
  } else if (Array.isArray(rawDetail)) {
    fieldErrors.push(
      ...rawDetail.map((d) => ({
        field: d.loc.filter((l) => l !== 'body').join('.'),
        message: d.msg,
      }))
    )
    detail = fieldErrors.map((fe) => `${fe.field}: ${fe.message}`).join('; ')
  }

  if (!detail && status >= 500) {
    detail = 'Error interno del servidor. Intente nuevamente mas tarde.'
  }
  if (!detail && status === 404) {
    detail = 'Recurso no encontrado.'
  }
  if (!detail && status === 403) {
    detail = 'No tiene permisos para realizar esta accion.'
  }
  if (!detail && status === 401) {
    detail = 'Sesion expirada. Inicie sesion nuevamente.'
  }
  if (!detail) {
    detail = e?.message || 'Error inesperado.'
  }

  return {
    status,
    detail,
    code: e?.code,
    fieldErrors: fieldErrors.length > 0 ? fieldErrors : undefined,
    isNetworkError: false,
    isValidationError: status === 422,
    isServerError: status >= 500,
    isAuthError: status === 401 || status === 403,
  }
}

export function getErrorMessage(error: unknown): string {
  const e = error as AxiosErrorLike
  if (e?.userMessage) return e.userMessage
  return parseApiError(error).detail
}
