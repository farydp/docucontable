import { useState, useEffect } from 'react'

const TIPOS_DOCUMENTO = [
  'factura_compra', 'factura_venta', 'vale', 'recibo_caja',
  'tiquete_pos', 'nota_credito', 'nota_debito', 'otro',
]

function ConfianzaBadge({ value }) {
  if (value == null) return null
  const pct = Math.round(value * 100)
  const color = value >= 0.85 ? 'bg-green-100 text-green-800 border-green-200'
    : value >= 0.6 ? 'bg-yellow-100 text-yellow-800 border-yellow-200'
    : 'bg-red-100 text-red-800 border-red-200'
  return (
    <span className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-sm font-medium border ${color}`}>
      <span className="w-2 h-2 rounded-full bg-current opacity-60" />
      Confianza de extracción: {pct}%
    </span>
  )
}

function fmt(v) {
  if (v == null || v === '') return ''
  return Number(v).toLocaleString('es-CO', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

export default function ExtractedDataForm({ document, pucAccounts, onSave }) {
  const [form, setForm] = useState({
    tipo_documento: document.tipo_documento || 'otro',
    numero_documento: document.numero_documento || '',
    prefijo: document.prefijo || '',
    cufe: document.cufe || '',
    fecha_emision: document.fecha_emision || '',
    fecha_vencimiento: document.fecha_vencimiento || '',
    subtotal: document.subtotal || '',
    iva: document.iva || '',
    rete_fuente: document.rete_fuente || '',
    rete_ica: document.rete_ica || '',
    rete_iva: document.rete_iva || '',
    inc: document.inc || '',
    total: document.total || '',
    cuenta_puc_confirmada: document.cuenta_puc_confirmada || document.cuenta_puc_sugerida || '',
    notas: document.notas || '',
  })

  const proveedor = document.extracted_data?.proveedor || {}

  const field = (key) => ({
    value: form[key],
    onChange: (e) => setForm({ ...form, [key]: e.target.value }),
  })

  const handleSubmit = (e) => {
    e.preventDefault()
    onSave(form)
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Badge de confianza */}
      <div className="flex items-center gap-4 flex-wrap">
        <ConfianzaBadge value={document.confianza_extraccion} />
        {document.status && (
          <span className="text-sm text-gray-500">Estado: <strong>{document.status}</strong></span>
        )}
      </div>

      {/* Datos básicos */}
      <section className="card space-y-4">
        <h3 className="font-semibold text-gray-800">Datos del documento</h3>
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Tipo de documento</label>
            <select className="input" {...field('tipo_documento')}>
              {TIPOS_DOCUMENTO.map((t) => (
                <option key={t} value={t}>{t.replace(/_/g, ' ')}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Número</label>
            <input className="input" type="text" placeholder="001-234" {...field('numero_documento')} />
          </div>
          <div>
            <label className="label">Prefijo</label>
            <input className="input" type="text" placeholder="FV" {...field('prefijo')} />
          </div>
          <div>
            <label className="label">Fecha emisión</label>
            <input className="input" type="date" {...field('fecha_emision')} />
          </div>
          <div>
            <label className="label">Fecha vencimiento</label>
            <input className="input" type="date" {...field('fecha_vencimiento')} />
          </div>
          <div className="col-span-2">
            <label className="label">CUFE</label>
            <input className="input" type="text" placeholder="Código único de factura electrónica" {...field('cufe')} />
          </div>
        </div>
      </section>

      {/* Proveedor (solo lectura, extraído por IA) */}
      {proveedor.razon_social && (
        <section className="card space-y-3">
          <h3 className="font-semibold text-gray-800">Proveedor detectado</h3>
          <div className="grid grid-cols-2 gap-3 text-sm">
            <div>
              <span className="label">Razón social</span>
              <p className="text-gray-900 font-medium">{proveedor.razon_social || '—'}</p>
            </div>
            <div>
              <span className="label">NIT / Documento</span>
              <p className="text-gray-900 font-medium">
                {proveedor.tipo_documento} {proveedor.numero_documento}
                {proveedor.digito_verificacion ? `-${proveedor.digito_verificacion}` : ''}
              </p>
            </div>
            {proveedor.ciudad && (
              <div>
                <span className="label">Ciudad</span>
                <p className="text-gray-900">{proveedor.ciudad}</p>
              </div>
            )}
            {proveedor.email && (
              <div>
                <span className="label">Email</span>
                <p className="text-gray-900">{proveedor.email}</p>
              </div>
            )}
          </div>
          <p className="text-xs text-gray-400">Este tercero fue detectado automáticamente y guardado en su base de datos.</p>
        </section>
      )}

      {/* Impuestos */}
      <section className="card space-y-4">
        <h3 className="font-semibold text-gray-800">Valores e impuestos (COP)</h3>
        <div className="grid grid-cols-3 gap-4">
          {[
            ['subtotal', 'Subtotal'],
            ['iva', 'IVA'],
            ['rete_fuente', 'Retefuente'],
            ['rete_ica', 'ReteICA'],
            ['rete_iva', 'ReteIVA'],
            ['inc', 'INC'],
            ['total', 'Total'],
          ].map(([key, label]) => (
            <div key={key}>
              <label className="label">{label}</label>
              <input className="input" type="number" step="0.01" min="0" {...field(key)} />
            </div>
          ))}
        </div>
      </section>

      {/* Cuenta PUC */}
      <section className="card space-y-3">
        <h3 className="font-semibold text-gray-800">Cuenta PUC</h3>
        {document.cuenta_puc_sugerida && (
          <p className="text-sm text-blue-600">
            Sugerida por IA: <strong>{document.cuenta_puc_sugerida}</strong>
          </p>
        )}
        <div>
          <label className="label">Cuenta confirmada</label>
          <input
            className="input"
            type="text"
            list="puc-options"
            placeholder="Ej: 5135"
            {...field('cuenta_puc_confirmada')}
          />
          <datalist id="puc-options">
            {(pucAccounts || []).map((acc) => (
              <option key={acc.id} value={acc.codigo}>{acc.codigo} — {acc.nombre}</option>
            ))}
          </datalist>
        </div>
      </section>

      {/* Notas */}
      <section className="card">
        <label className="label">Notas del contador</label>
        <textarea
          className="input resize-none"
          rows={3}
          placeholder="Observaciones adicionales..."
          {...field('notas')}
        />
      </section>

      <div className="flex justify-end">
        <button type="submit" className="btn-primary">
          Guardar cambios
        </button>
      </div>
    </form>
  )
}
