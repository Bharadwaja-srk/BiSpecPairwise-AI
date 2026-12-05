import { useEffect, useState, type ReactNode } from 'react'
import { Dna } from 'lucide-react'

const SESSION_KEY = 'bspai-welcome-seen'
const WELCOME_DURATION = 3000

function shouldShowWelcome() {
  try {
    return sessionStorage.getItem(SESSION_KEY) !== 'true'
  } catch {
    return true
  }
}

export function WelcomeScreen({ children }: { children: ReactNode }) {
  const [showWelcome, setShowWelcome] = useState(shouldShowWelcome)

  function dismiss() {
    try {
      sessionStorage.setItem(SESSION_KEY, 'true')
    } catch {
      // The intro can still be dismissed if browser storage is restricted.
    }
    setShowWelcome(false)
  }

  useEffect(() => {
    if (!showWelcome) return
    const timer = window.setTimeout(dismiss, WELCOME_DURATION)
    return () => window.clearTimeout(timer)
  }, [showWelcome])

  return <>
    <div hidden={showWelcome}>{children}</div>
    {showWelcome && <main className="welcome-screen" aria-labelledby="bspai-welcome-title">
      <div className="welcome-mark" aria-hidden="true"><Dna size={38} strokeWidth={1.6} /></div>
      <h1 id="bspai-welcome-title">Welcome to <span>BSPAI</span></h1>
      <button className="welcome-skip" type="button" onClick={dismiss} autoFocus>
        Skip intro <span aria-hidden="true">→</span>
      </button>
    </main>}
  </>
}
