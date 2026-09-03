import { useState } from 'react'
import { crearTurno } from './api'
import { CustomerStep } from './components/CustomerStep'
import { DateTimeStep } from './components/DateTimeStep'
import { ServiceStep } from './components/ServiceStep'
import type { DatosCliente, Servicio } from './types'
import './App.css'

type Paso = 'servicio' | 'horario' | 'datos' | 'confirmado'

function App() {
  const [paso, setPaso] = useState<Paso>('servicio')
  const [servicio, setServicio] = useState<Servicio | null>(null)
  const [horario, setHorario] = useState<string | null>(null)
  const [linkPago, setLinkPago] = useState<string | null>(null)
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState('')

  const reiniciar = () => {
    setPaso('servicio')
    setServicio(null)
    setHorario(null)
    setLinkPago(null)
    setError('')
  }

  const handleReserva = async (datos: DatosCliente) => {
    if (!servicio || !horario) return
    setEnviando(true)
    setError('')
    try {
      const { link_pago } = await crearTurno(servicio.id, horario, datos)
      setLinkPago(link_pago)
      setPaso('confirmado')
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Error al reservar')
    } finally {
      setEnviando(false)
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="app-header-top">
          <h1>Reservar turno</h1>
          <a
            className="code-link"
            href="https://github.com/bereail/turnero"
            target="_blank"
            rel="noreferrer"
          >
            Ver código
          </a>
        </div>
        {servicio && paso !== 'confirmado' && (
          <p className="breadcrumb">{servicio.nombre}{horario ? ` · ${horario.slice(11, 16)}hs` : ''}</p>
        )}
      </header>

      <main className="app-main">
        {paso === 'servicio' && (
          <ServiceStep
            onSelect={(s) => {
              setServicio(s)
              setPaso('horario')
            }}
          />
        )}

        {paso === 'horario' && servicio && (
          <DateTimeStep
            servicio={servicio}
            onSelect={(h) => {
              setHorario(h)
              setPaso('datos')
            }}
          />
        )}

        {paso === 'datos' && (
          <>
            {error && <p className="error">{error}</p>}
            <CustomerStep onSubmit={handleReserva} loading={enviando} />
          </>
        )}

        {paso === 'confirmado' && (
          <div className="confirmacion">
            {linkPago ? (
              <>
                <p>¡Turno reservado! Para confirmarlo, pagá la seña:</p>
                <a className="submit-btn" href={linkPago}>
                  Pagar seña con Mercado Pago
                </a>
              </>
            ) : (
              <p>¡Turno confirmado! Te esperamos.</p>
            )}
            <button className="link-btn" onClick={reiniciar}>
              Reservar otro turno
            </button>
          </div>
        )}
      </main>
    </div>
  )
}

export default App
