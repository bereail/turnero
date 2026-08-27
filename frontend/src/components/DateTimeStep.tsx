import { useEffect, useState } from 'react'
import { listarHorarios } from '../api'
import type { Servicio } from '../types'

function proximosDias(cantidad: number): string[] {
  const dias: string[] = []
  const hoy = new Date()
  for (let i = 0; i < cantidad; i++) {
    const d = new Date(hoy)
    d.setDate(hoy.getDate() + i)
    dias.push(d.toISOString().slice(0, 10))
  }
  return dias
}

function formatearDia(iso: string): string {
  const [, m, d] = iso.split('-')
  return `${d}/${m}`
}

function formatearHora(iso: string): string {
  return iso.slice(11, 16)
}

export function DateTimeStep({
  servicio,
  onSelect,
}: {
  servicio: Servicio
  onSelect: (horarioIso: string) => void
}) {
  const dias = proximosDias(7)
  const [diaSeleccionado, setDiaSeleccionado] = useState(dias[0])
  const [horarios, setHorarios] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    setLoading(true)
    setError('')
    listarHorarios(servicio.id, diaSeleccionado)
      .then((r) => setHorarios(r.horarios))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [servicio.id, diaSeleccionado])

  return (
    <div>
      <div className="day-picker">
        {dias.map((d) => (
          <button
            key={d}
            className={`day-btn ${d === diaSeleccionado ? 'active' : ''}`}
            onClick={() => setDiaSeleccionado(d)}
          >
            {formatearDia(d)}
          </button>
        ))}
      </div>

      {loading && <p className="hint">Buscando horarios...</p>}
      {error && <p className="error">{error}</p>}
      {!loading && !error && horarios.length === 0 && (
        <p className="hint">No hay horarios disponibles ese día.</p>
      )}

      <div className="time-grid">
        {horarios.map((h) => (
          <button key={h} className="time-btn" onClick={() => onSelect(h)}>
            {formatearHora(h)}
          </button>
        ))}
      </div>
    </div>
  )
}
