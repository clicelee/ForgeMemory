import { useEffect, useState } from 'react'
import { Loader2 } from 'lucide-react'
import { checkHealth } from '../lib/api'

const RETRY_MS = 5000
const PATIENCE_MS = 3000
const GIVE_UP_MS = 5 * 60 * 1000

/** Free servers sleep when nobody uses them. Wake the server and say so while it starts. */
const ServerStatus = () => {
  const [status, setStatus] = useState<'ready' | 'starting' | 'unavailable'>('ready')

  useEffect(() => {
    let isActive = true
    let retry: ReturnType<typeof setTimeout>
    const patience = setTimeout(() => setStatus('starting'), PATIENCE_MS)
    const giveUp = setTimeout(() => setStatus('unavailable'), GIVE_UP_MS)

    const check = async () => {
      try {
        await checkHealth()
        clearTimeout(patience)
        clearTimeout(giveUp)
        if (isActive) setStatus('ready')
      } catch {
        if (isActive) retry = setTimeout(check, RETRY_MS)
      }
    }
    check()

    return () => {
      isActive = false
      clearTimeout(patience)
      clearTimeout(giveUp)
      clearTimeout(retry)
    }
  }, [])

  if (status === 'ready') return null

  return (
    <div role="status" className="bg-amber-50 border-b border-amber-200 text-amber-900 text-sm px-4 py-3 flex items-center justify-center gap-2">
      {status === 'starting' && <Loader2 className="w-4 h-4 animate-spin shrink-0" />}
      <span>
        {status === 'starting'
          ? 'The server is starting. This can take a few minutes after a quiet period.'
          : 'The server is not available right now. Please try again later.'}
      </span>
    </div>
  )
}

export default ServerStatus
