import { useState } from 'react'
import type { FormEvent } from 'react'
import type { DatosCliente } from '../types'

export function CustomerStep({
  onSubmit,
  loading,
}: {
  onSubmit: (datos: DatosCliente) => void
  loading: boolean
}) {
  const [nombre, setNombre] = useState('')
  const [email, setEmail] = useState('')
  const [telefono, setTelefono] = useState('')

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault()
    onSubmit({ cliente_nombre: nombre, cliente_email: email, cliente_telefono: telefono })
  }

  return (
    <form className="customer-form" onSubmit={handleSubmit}>
      <label>
        Nombre y apellido
        <input value={nombre} onChange={(e) => setNombre(e.target.value)} required />
      </label>
      <label>
        Email
        <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
      </label>
      <label>
        Teléfono (opcional)
        <input value={telefono} onChange={(e) => setTelefono(e.target.value)} />
      </label>
      <button type="submit" className="submit-btn" disabled={loading}>
        {loading ? 'Reservando...' : 'Reservar y pagar seña'}
      </button>
    </form>
  )
}
