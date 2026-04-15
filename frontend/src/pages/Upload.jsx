import { useState, useRef, useCallback } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import Layout from '../components/Layout'
import ExtractedDataForm from '../components/ExtractedDataForm'
import ExportButton from '../components/ExportButton'
import { getCompanies, getCompanyPuc, uploadDocument, updateDocument, getDocument } from '../services/api'

export default function Upload() {
  const qc = useQueryClient()
  const fileInputRef = useRef(null)

  const [selectedCompanyId, setSelectedCompanyId] = useState('')
  const [dragOver, setDragOver] = useState(false)
  const [previewUrl, setPreviewUrl] = useState(null)
  const [pendingFile, setPendingFile] = useState(null)
  const [uploadedDoc, setUploadedDoc] = useState(null)
  const [polling, setPolling] = useState(false)
  const [saveSuccess, setSaveSuccess] = useState(false)

  const { data: companies = [] } = useQuery({
    queryKey: ['companies'],
    queryFn: () => getCompanies().then((r) => r.data),
    onSuccess: (data) => {
      if (data.length > 0 && !selectedCompanyId) setSelectedCompanyId(data[0].id)
    },
  })

  const { data: pucAccounts = [] } = useQuery({
    queryKey: ['puc', selectedCompanyId],
    queryFn: () => getCompanyPuc(selectedCompanyId).then((r) => r.data),
    enabled: !!selectedCompanyId,
  })

  const uploadMutation = useMutation({
    mutationFn: ({ companyId, file }) => uploadDocument(companyId, file),
    onSuccess: (data) => {
      const doc = data.data
      setUploadedDoc(doc)
      // Polling hasta que el pipeline termine
      setPolling(true)
      pollDocument(doc.id)
    },
  })

  const saveMutation = useMutation({
    mutationFn: ({ docId, form }) => updateDocument(selectedCompanyId, docId, form),
    onSuccess: (data) => {
      setUploadedDoc(data.data)
      setSaveSuccess(true)
      setTimeout(() => setSaveSuccess(false), 3000)
      qc.invalidateQueries(['documents'])
    },
  })

  const pollDocument = useCallback((docId) => {
    const interval = setInterval(async () => {
      try {
        const { data } = await getDocument(selectedCompanyId, docId)
        if (data.status !== 'pending') {
          setUploadedDoc(data)
          setPolling(false)
          clearInterval(interval)
        }
      } catch {
        clearInterval(interval)
        setPolling(false)
      }
    }, 2000)
    // Detener polling después de 3 minutos
    setTimeout(() => clearInterval(interval), 180_000)
  }, [selectedCompanyId])

  const handleFile = (file) => {
    if (!file) return
    setPendingFile(file)
    setPreviewUrl(URL.createObjectURL(file))
    setUploadedDoc(null)
    setSaveSuccess(false)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    const file = e.dataTransfer.files[0]
    if (file) handleFile(file)
  }

  const handleProcess = () => {
    if (!selectedCompanyId || !pendingFile) return
    uploadMutation.mutate({ companyId: selectedCompanyId, file: pendingFile })
  }

  const handleReset = () => {
    setPendingFile(null)
    setPreviewUrl(null)
    setUploadedDoc(null)
    setSaveSuccess(false)
    setPolling(false)
  }

  return (
    <Layout>
      <div className="p-8 max-w-5xl mx-auto">
        <h1 className="text-2xl font-bold text-gray-900 mb-6">Subir documento</h1>

        {/* Selector de empresa */}
        <div className="card mb-6">
          <label className="label">Empresa activa</label>
          <select
            className="input max-w-sm"
            value={selectedCompanyId}
            onChange={(e) => setSelectedCompanyId(e.target.value)}
          >
            <option value="">— Seleccione una empresa —</option>
            {companies.map((c) => (
              <option key={c.id} value={c.id}>
                {c.razon_social} · NIT {c.nit}
              </option>
            ))}
          </select>
        </div>

        <div className="grid grid-cols-2 gap-6">
          {/* Zona de carga */}
          <div className="space-y-4">
            <div
              className={`border-2 border-dashed rounded-xl p-8 text-center transition-colors cursor-pointer ${
                dragOver ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-blue-400 hover:bg-gray-50'
              }`}
              onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
              onDragLeave={() => setDragOver(false)}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current?.click()}
            >
              {previewUrl ? (
                <img
                  src={previewUrl}
                  alt="Preview"
                  className="max-h-64 mx-auto rounded-lg object-contain shadow"
                />
              ) : (
                <>
                  <svg className="w-12 h-12 mx-auto text-gray-300 mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
                      d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
                  </svg>
                  <p className="text-gray-600 font-medium">Arrastre la imagen aquí</p>
                  <p className="text-sm text-gray-400 mt-1">o haga clic para seleccionar</p>
                  <p className="text-xs text-gray-400 mt-2">JPG, PNG, WEBP, HEIC, PDF</p>
                </>
              )}
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*,.pdf"
                className="hidden"
                onChange={(e) => handleFile(e.target.files[0])}
              />
            </div>

            <div className="flex gap-3">
              <button
                className="btn-primary flex-1"
                onClick={handleProcess}
                disabled={!pendingFile || !selectedCompanyId || uploadMutation.isPending || polling}
              >
                {uploadMutation.isPending || polling ? (
                  <>
                    <svg className="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                    </svg>
                    {polling ? 'Procesando con IA...' : 'Subiendo...'}
                  </>
                ) : 'Procesar documento'}
              </button>
              {(pendingFile || uploadedDoc) && (
                <button className="btn-secondary" onClick={handleReset}>Limpiar</button>
              )}
            </div>

            {uploadMutation.isError && (
              <div className="bg-red-50 border border-red-200 text-red-700 rounded-lg p-3 text-sm">
                {uploadMutation.error?.response?.data?.detail || 'Error al procesar el documento'}
              </div>
            )}

            {polling && (
              <div className="bg-blue-50 border border-blue-200 text-blue-700 rounded-lg p-3 text-sm">
                El documento está siendo procesado con IA. Esto puede tomar unos segundos...
              </div>
            )}
          </div>

          {/* Formulario de datos extraídos */}
          <div>
            {uploadedDoc && uploadedDoc.status !== 'pending' ? (
              <div className="space-y-4">
                {saveSuccess && (
                  <div className="bg-green-50 border border-green-200 text-green-700 rounded-lg p-3 text-sm">
                    Cambios guardados correctamente.
                  </div>
                )}
                <ExtractedDataForm
                  document={uploadedDoc}
                  pucAccounts={pucAccounts}
                  onSave={(form) => saveMutation.mutate({ docId: uploadedDoc.id, form })}
                />
                <div className="card">
                  <ExportButton
                    companyId={selectedCompanyId}
                    docId={uploadedDoc.id}
                    onSuccess={() => qc.invalidateQueries(['documents'])}
                  />
                </div>
              </div>
            ) : (
              <div className="card flex flex-col items-center justify-center min-h-64 text-gray-400">
                <svg className="w-12 h-12 mb-3 opacity-40" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
                    d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                </svg>
                <p className="text-sm">Los datos extraídos aparecerán aquí</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </Layout>
  )
}
