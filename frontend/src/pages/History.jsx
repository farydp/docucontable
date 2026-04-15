import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import Layout from '../components/Layout'
import { getCompanies, getDocuments, deleteDocument } from '../services/api'

const STATUS_OPTIONS = ['', 'pending', 'extracted', 'reviewed', 'exported']
const STATUS_LABELS = {
  '': 'Todos',
  pending: 'Pendiente',
  extracted: 'Extraído',
  reviewed: 'Revisado',
  exported: 'Exportado',
}
const STATUS_COLORS = {
  pending:   'bg-yellow-100 text-yellow-800',
  extracted: 'bg-blue-100 text-blue-800',
  reviewed:  'bg-purple-100 text-purple-800',
  exported:  'bg-green-100 text-green-800',
}

function fmt(amount) {
  if (!amount) return '—'
  return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(amount)
}

export default function History() {
  const qc = useQueryClient()
  const [companyId, setCompanyId] = useState('')
  const [filters, setFilters] = useState({ status: '', fecha_desde: '', fecha_hasta: '', tipo: '' })

  const { data: companies = [] } = useQuery({
    queryKey: ['companies'],
    queryFn: () => getCompanies().then((r) => r.data),
    onSuccess: (data) => {
      if (data.length > 0 && !companyId) setCompanyId(data[0].id)
    },
  })

  const activeParams = Object.fromEntries(
    Object.entries(filters).filter(([, v]) => v !== '')
  )

  const { data: documents = [], isLoading } = useQuery({
    queryKey: ['documents', companyId, activeParams],
    queryFn: () => getDocuments(companyId, activeParams).then((r) => r.data),
    enabled: !!companyId,
  })

  const deleteMutation = useMutation({
    mutationFn: (docId) => deleteDocument(companyId, docId),
    onSuccess: () => qc.invalidateQueries(['documents']),
  })

  const handleDelete = (doc) => {
    if (window.confirm(`¿Eliminar el documento "${doc.numero_documento || doc.id}"?`)) {
      deleteMutation.mutate(doc.id)
    }
  }

  return (
    <Layout>
      <div className="p-8">
        <h1 className="text-2xl font-bold text-gray-900 mb-6">Historial de documentos</h1>

        {/* Filtros */}
        <div className="card mb-6">
          <div className="grid grid-cols-5 gap-4">
            <div>
              <label className="label">Empresa</label>
              <select className="input" value={companyId} onChange={(e) => setCompanyId(e.target.value)}>
                {companies.map((c) => (
                  <option key={c.id} value={c.id}>{c.razon_social}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">Estado</label>
              <select
                className="input"
                value={filters.status}
                onChange={(e) => setFilters({ ...filters, status: e.target.value })}
              >
                {STATUS_OPTIONS.map((s) => (
                  <option key={s} value={s}>{STATUS_LABELS[s]}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">Tipo</label>
              <select
                className="input"
                value={filters.tipo}
                onChange={(e) => setFilters({ ...filters, tipo: e.target.value })}
              >
                <option value="">Todos</option>
                {['factura_compra','factura_venta','vale','recibo_caja','tiquete_pos','nota_credito','nota_debito','otro'].map((t) => (
                  <option key={t} value={t}>{t.replace(/_/g,' ')}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">Desde</label>
              <input
                type="date"
                className="input"
                value={filters.fecha_desde}
                onChange={(e) => setFilters({ ...filters, fecha_desde: e.target.value })}
              />
            </div>
            <div>
              <label className="label">Hasta</label>
              <input
                type="date"
                className="input"
                value={filters.fecha_hasta}
                onChange={(e) => setFilters({ ...filters, fecha_hasta: e.target.value })}
              />
            </div>
          </div>
          <div className="mt-3">
            <button
              className="btn-secondary text-sm"
              onClick={() => setFilters({ status: '', fecha_desde: '', fecha_hasta: '', tipo: '' })}
            >
              Limpiar filtros
            </button>
          </div>
        </div>

        {/* Tabla */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold text-gray-800">
              {documents.length} documento{documents.length !== 1 ? 's' : ''}
            </h2>
          </div>

          {isLoading ? (
            <div className="text-center py-12 text-gray-400">
              <svg className="animate-spin w-8 h-8 mx-auto mb-2" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              Cargando...
            </div>
          ) : documents.length === 0 ? (
            <div className="text-center py-12 text-gray-400">
              <p>No hay documentos con los filtros aplicados.</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-100">
                    {['Fecha', 'Tipo', 'Número', 'Proveedor/Cliente', 'Total', 'Estado', 'Acciones'].map((h) => (
                      <th key={h} className="text-left py-2 px-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {documents.map((doc) => (
                    <tr key={doc.id} className="hover:bg-gray-50">
                      <td className="py-3 px-3 text-gray-600">
                        {doc.fecha_emision
                          ? new Date(doc.fecha_emision + 'T00:00:00').toLocaleDateString('es-CO')
                          : '—'}
                      </td>
                      <td className="py-3 px-3 text-gray-600 capitalize">
                        {doc.tipo_documento.replace(/_/g, ' ')}
                      </td>
                      <td className="py-3 px-3 text-gray-700">
                        {doc.prefijo ? `${doc.prefijo}-` : ''}{doc.numero_documento || '—'}
                      </td>
                      <td className="py-3 px-3 font-medium text-gray-900">
                        {doc.extracted_data?.proveedor?.razon_social || '—'}
                        {doc.extracted_data?.proveedor?.numero_documento && (
                          <span className="block text-xs text-gray-400 font-normal">
                            NIT {doc.extracted_data.proveedor.numero_documento}
                          </span>
                        )}
                      </td>
                      <td className="py-3 px-3 font-semibold text-gray-900">{fmt(doc.total)}</td>
                      <td className="py-3 px-3">
                        <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${STATUS_COLORS[doc.status] || ''}`}>
                          {STATUS_LABELS[doc.status] || doc.status}
                        </span>
                      </td>
                      <td className="py-3 px-3">
                        <button
                          onClick={() => handleDelete(doc)}
                          className="text-red-500 hover:text-red-700 text-xs font-medium"
                          disabled={deleteMutation.isPending}
                        >
                          Eliminar
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </Layout>
  )
}
