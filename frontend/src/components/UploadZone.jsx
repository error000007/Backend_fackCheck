import { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, FileText } from 'lucide-react'
import { motion } from 'framer-motion'

export default function UploadZone({ onUpload, disabled }) {
  const onDrop = useCallback(
    (acceptedFiles) => {
      if (acceptedFiles.length > 0 && !disabled) {
        onUpload(acceptedFiles[0])
      }
    },
    [onUpload, disabled]
  )

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    maxFiles: 1,
    disabled,
  })

  return (
    <motion.div
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div
        {...getRootProps()}
        className={`upload-zone ${isDragActive ? 'drag-active' : ''}`}
        id="upload-zone"
      >
        <input {...getInputProps()} id="file-input" />
        <div className="upload-icon">
          {isDragActive ? <FileText size={32} /> : <Upload size={32} />}
        </div>
        <h3>
          {isDragActive ? 'Drop your PDF here' : 'Upload a PDF to fact-check'}
        </h3>
        <p>
          Drag & drop your document or{' '}
          <span className="browse-link">browse files</span>
        </p>
        <p style={{ marginTop: 8, fontSize: '0.78rem', color: 'var(--text-muted)' }}>
          Supports PDF files up to 10 MB
        </p>
      </div>
    </motion.div>
  )
}
