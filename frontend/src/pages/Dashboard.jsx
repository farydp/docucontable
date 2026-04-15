import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import Layout from '../components/Layout'
import { getCompanies, getDocuments } from '../services/api'

const STATUS_CONFIG = {
  pending:   { label: 'Pendiente',  color: 'bg-yellow-100 text-yellow-700' },
  extracted: { label: 'Extraído',   color: 'bg-blue-100 text-blue-700' },
  reviewed:  { label: 'Revisado',   color: 'bg-purple-100 text-purple-700' },
  exported:  { label: 'Exportado',  color: 'bg-green-100 text-green-700' },
}

function fmt(amount) {
  if (!amount) return '—'
  return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(amount)
}

function StatCard({ label, value, sub, color = 'blue' }) {
  const colors = {
    blue: 'bg-blue-50 text-blue-700 border-blue-100',
    green: 'bg-green-50 text-green-700 border-green-100',
    yellow: 'bg-yellow-50 text-yellow-700 border-yellow-100',
    purple: 'bg-purple-50 text-purple-700 border-purple-100',
  }
  return (
    <div className={`rounded-xl border p-5 ${colors[color]}`}>
      <p className="text-sm font-medium opacity-70">{label}</p>
      <p className="text-3xl font-bold mt-1">{value}</p>
      {sub && <p className="text-xs mt-1 opacity-60">{sub}</p>}
    </div>
  )
}

export default function Dashboard() {
  const { data: companies = [] } = useQuery({
    queryKey: ['companies'],
    queryFn: () => getCompanies().then((r) => r.data),
  })

  const activeCompany = companies[0]

  const { data: documents = [] } = useQuery({
    queryKey: ['documents', activeCompany?.id],
    queryFn: () => getDocuments(activeCompany.id).then((r) => r.data),
    enabled: !!activeCompany?.id,
  })

  const today = new Date().toISOString().split('T')[0]
  const weekAgo = new Date(Date.now() - 7 * 86400000).toISOString().split('T')[0]
  const monthAgo = new Date(Date.now() - 30 * 86400000).toISOString().split('T')[0]

  const docsHoy = documents.filter((d) => d.created_at?.startsWith(today)).length
  const docsSemana = documents.filter((d) => d.created_at >= weekAgo).length
  const docsMes = documents.filter((d) => d.created_at >= monthAgo).length
  const exportados = documents.filter((d) => d.status === 'exported').length

  const recent = documents.slice(0, 10)

  return (
    <Layout>
      <div className="p-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
            {activeCompany && (
              <p className="text-gray-500 mt-1">
                {activeCompany.razon_social} · NIT {activeCompany.nit}-{activeCompany.digito_verificacion}
              </p>
            )}
          </div>
          <Link to="/upload" className="btn-primary">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d="M12 4v16m8-8H4" />
            </svg>
            Nuevo documento
          </Link>
        </div>

        {/* Métricas */}
        <div className="grid grid-cols-4 gap-4 mb-8">
          <StatCard label="Documentos hoy" value={docsHoy} color="blue" />
          <StatCard label="Esta semana" value={docsSemana} color="purple" />
          <StatCard label="Este mes" value={docsMes} color="yellow" />
          <StatCard label="Exportados" value={exportados} sub="a Google Sheets" color="green" />
        </div>

        {/* Estado Google Sheets */}
        {activeCompany && (
          <div className={`mb-6 flex items-center gap-3 px-4 py-3 rounded-lg border text-sm ${
            activeCompany.sheets_spreadsheet_id
              ? 'bg-green-50 border-green-200 text-green-700'
              : 'bg-amber-50 border-amber-200 text-amber-700'
          }`}>
            <svg className="w-4 h-4 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                d={activeCompany.sheets_spreadsheet_id
                  ? "M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                  : "M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
                } />
            </svg>
            {activeCompany.sheets_spreadsheet_id
              ? 'Google Sheets conectado correctamente'
              : 'Google Sheets no configurado — actualice la empresa con el ID del spreadsheet'}
          </div>
        )}

        {/* Últimos documentos */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold text-gray-800">Últimos documentos</h2>
            <Link to="/history" className="text-sm text-blue-600 hover:underline">Ver todos</Link>
          </div>

          {recent.length === 0 ? (
            <div className="text-center py-12 text-gray-400">
              <svg className="w-12 h-12 mx-auto mb-3 opacity-40" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
                  d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              <p>No hay documentos aún. <Link to="/upload" className="text-blue-600 hover:underline">Suba el primero</Link>.</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-100">
                    {['Fecha', 'Tipo', 'Número', 'Proveedor', 'Total', 'Estado'].map((h) => (
                      <th key={h} className="text-left py-2 px-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {recent.map((doc) => {
                    const st = STATUS_CONFIG[doc.status] || STATUS_CONFIG.pending
                    return (
                      <tr key={doc.id} className="hover:bg-gray-50">
                        <td className="py-2.5 px-3 text-gray-600">
                          {doc.fecha_emision
                            ? new Date(doc.fecha_emision + 'T00:00:00').toLocaleDateString('es-CO')
                            : '—'}
                        </td>
                        <td className="py-2.5 px-3 text-gray-600 capitalize">
                          {doc.tipo_documento.replace(/_/g, ' ')}
                        </td>
                        <td className="py-2.5 px-3 text-gray-600">{doc.numero_documento || '—'}</td>
                        <td className="py-2.5 px-3 font-medium text-gray-900">
                          {doc.extracted_data?.proveedor?.razon_social || '—'}
                        </td>
                        <td className="py-2.5 px-3 font-semibold text-gray-900">{fmt(doc.total)}</td>
                        <td className="py-2.5 px-3">
                          <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${st.color}`}>
                            {st.label}
                          </span>
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </Layout>
  )
}
