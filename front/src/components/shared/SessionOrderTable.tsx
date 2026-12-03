export interface SessionOrderItem {
  id: string
  position: number
  order_kind: 'session_order' | 'agenda' | 'unclassified'
  section: string
  text: string
  committee: string | null
  expediente: string | null
  despacho: string | null
  item_type: string | null
  is_fragment: boolean
  review_status: string
  source: {
    image_file: string
    image_id: string
    observations?: string[] | string
    block: { texto_ocr: string }
  }
}

export default function SessionOrderTable({ items, title }: { items: SessionOrderItem[]; title: string }) {
  return (
    <section className="space-y-3">
      <h2 className="text-lg font-semibold text-gray-900">{title} <span className="text-sm font-normal text-gray-500">({items.length} bloques)</span></h2>
      {items.length === 0 ? (
        <p className="rounded-lg border border-gray-200 p-8 text-center text-sm text-gray-500">No hay bloques identificados en {title.toLocaleLowerCase('es')}.</p>
      ) : (
        <div className="overflow-x-auto rounded-lg border border-gray-200 bg-white">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-gray-200 bg-gray-50 text-xs uppercase text-gray-500">
              <tr>
                <th className="px-4 py-3">#</th>
                <th className="px-4 py-3">Expediente / Despacho</th>
                <th className="px-4 py-3">Asunto</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {items.map((item, index) => (
                <tr key={item.id} className="align-top hover:bg-gray-50">
                  <td className="px-4 py-4 text-gray-500">{index + 1}</td>
                  <td className="px-4 py-4 whitespace-nowrap">
                    <p>Expte.: {item.expediente || 'Sin identificar'}</p>
                    <p className="mt-1 text-gray-500">Despacho: {item.despacho || '—'}</p>
                    {item.item_type && <p className="mt-2 text-xs text-gray-500 whitespace-normal">{item.item_type}</p>}
                    {item.is_fragment && <span className="mt-2 inline-block rounded bg-amber-50 px-2 py-1 text-xs text-amber-800">Fragmento / encabezado</span>}
                  </td>
                  <td className="min-w-72 px-4 py-4">
                    {item.section !== 'orden_del_dia' && item.section !== 'orden_de_la_sesion' && item.section !== 'sin_seccion_explicita' && (
                      <p className="mb-2 text-xs font-semibold text-gray-500">{item.section}</p>
                    )}
                    {item.committee && <p className="mb-2 text-xs font-medium text-gray-600">{item.committee}</p>}
                    <p className="whitespace-pre-wrap text-gray-900">{item.text}</p>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}
