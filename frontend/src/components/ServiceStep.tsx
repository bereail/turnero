import { useEffect, useState } from 'react'
import { listarServicios } from '../api'
import type { Servicio } from '../types'

export function ServiceStep({ onSelect }: { onSelect: (s: Servicio) => void }) {
  const [servicios, setServicios] = useState<Servicio[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    listarServicios()
      .then(setServicios)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <p className="hint">Cargando servicios...</p>
  if (error) return <p className="error">{error}</p>
  if (servicios.length === 0) return <p className="hint">Todavía no hay servicios cargados.</p>

  return (
    <div className="service-list">
      {servicios.map((s) => (
        <button key={s.id} className="service-card" onClick={() => onSelect(s)}>
          <div className="service-name">{s.nombre}</div>
          {s.descripcion && <div className="service-desc">{s.descripcion}</div>}
          <div className="service-meta">
            <span>{s.duracion_minutos} min</span>
            <span>${s.precio}</span>
            {s.porcentaje_seña > 0 && <span>Seña: {s.porcentaje_seña}%</span>}
          </div>
        </button>
      ))}
    </div>
  )
}
