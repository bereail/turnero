import type { DatosCliente, RespuestaCrearTurno, Servicio } from './types'

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.error || `Error ${res.status}`)
  }
  return res.json()
}

export function listarServicios(): Promise<Servicio[]> {
  return request('/servicios/')
}

export function listarHorarios(servicioId: number, dia: string): Promise<{ horarios: string[] }> {
  return request(`/servicios/${servicioId}/horarios/?dia=${dia}`)
}

export function crearTurno(
  servicioId: number,
  inicio: string,
  datos: DatosCliente,
): Promise<RespuestaCrearTurno> {
  return request('/turnos/', {
    method: 'POST',
    body: JSON.stringify({ servicio_id: servicioId, inicio, ...datos }),
  })
}
