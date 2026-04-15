const STATUS_CONFIG = {
  pending:   { label: 'Pendiente',  color: 'bg-yellow-100 text-yellow-800' },
  extracted: { label: 'Extraído',   color: 'bg-blue-100 text-blue-800' },
  reviewed:  { label: 'Revisado',   color: 'bg-purple-100 text-purple-800' },
  exported:  { label: 'Exportado',  color: 'bg-green-100 text-green-800' },
}

const TIPO_LABELS = {
  factura_compra: 'Factura Compra',
  factura_venta:  'Factura Venta',
  vale:           'Vale',
  recibo_caja:    'Recibo Caja',
  tiquete_pos:    'Tiquete POS',
  nota_credito:   'Nota Crédito',
  nota_debito:    'Nota Débito',
  otro:           'Otro',
}

function fmt(amount) {
  if (amount == null) return '—'
  return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(amount)
}

export default function InvoiceCard({ document, onClick }) {
  const status = STATUS_CONFIG[document.status] || STATUS_CONFIG.pending

  return (
    <div
      onClick={onClick}
      className="card hover:shadow-md transition-shadow cursor-pointer border-l-4 border-l-blue-500"
    >
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-2 mb-1">
            <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${status.color}`}>
              {status.label}
            </span>
            <span className="text-xs text-gray-500">
              {TIPO_LABELS[document.tipo_documento] || document.tipo_documento}
            </span>
          </div>

          <p className="font-semibold text-gray-900 truncate">
            {document.extracted_data?.proveedor?.razon_social || 'Sin proveedor'}
          </p>

          <div className="flex items-center gap-4 mt-2 text-sm text-gray-500">
            {document.numero_documento && (
              <span>#{document.numero_documento}</span>
            )}
            {document.fecha_emision && (
              <span>{new Date(document.fecha_emision + 'T00:00:00').toLocaleDateString('es-CO')}</span>
            )}
          </div>
        </div>

        <div className="text-right flex-shrink-0">
          <p className="text-lg font-bold text-gray-900">{fmt(document.total)}</p>
          {document.confianza_extraccion != null && (
            <p className={`text-xs mt-0.5 font-medium ${
              document.confianza_extraccion >= 0.85
                ? 'text-green-600'
                : document.confianza_extraccion >= 0.6
                ? 'text-yellow-600'
                : 'text-red-600'
            }`}>
              Confianza {Math.round(document.confianza_extraccion * 100)}%
            </p>
          )}
        </div>
      </div>
    </div>
  )
}
