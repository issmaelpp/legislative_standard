interface PaginationProps {
  page: number
  limit: number
  hasMore: boolean
  onPageChange: (page: number, limit: number) => void
  total?: number
}

export default function Pagination({ page, limit, hasMore, onPageChange, total }: PaginationProps) {
  const limitOptions = [25, 50, 100]

  return (
    <div className="flex items-center justify-between border-t border-gray-200 bg-white px-4 py-3">
      <div className="flex items-center gap-2">
        <span className="text-sm text-gray-700">
          Pagina {page}{total ? ` de ${Math.ceil(total / limit)}` : ''}
        </span>
        <select
          value={limit}
          onChange={(e) => onPageChange(1, Number(e.target.value))}
          className="rounded-md border border-gray-300 px-2 py-1 text-sm"
        >
          {limitOptions.map((opt) => (
            <option key={opt} value={opt}>{opt} por pagina</option>
          ))}
        </select>
      </div>
      <div className="flex gap-2">
        <button
          onClick={() => onPageChange(page - 1, limit)}
          disabled={page <= 1}
          className="rounded-md border border-gray-300 px-3 py-1 text-sm disabled:opacity-50"
        >
          Anterior
        </button>
        <button
          onClick={() => onPageChange(page + 1, limit)}
          disabled={!hasMore}
          className="rounded-md border border-gray-300 px-3 py-1 text-sm disabled:opacity-50"
        >
          Siguiente
        </button>
      </div>
    </div>
  )
}
