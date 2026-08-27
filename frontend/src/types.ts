export interface Servicio {
  id: number
  nombre: string
  descripcion: string
  duracion_minutos: number
  precio: string
  porcentaje_seña: number
}

export interface DatosCliente {
  cliente_nombre: string
  cliente_email: string
  cliente_telefono: string
}

export interface RespuestaCrearTurno {
  turno: {
    id: string
    estado: string
    monto_seña: string
  }
  link_pago: string | null
}
