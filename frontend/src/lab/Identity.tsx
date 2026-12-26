import { useEffect, useRef, useState } from 'react'
import { ArrowRight, Eye, EyeOff, Mail, LockKeyhole, Sun, Moon } from 'lucide-react'

export function Brand() {
  return (
    <span className="identity">
      <svg width="36" height="36" viewBox="0 0 40 40" aria-hidden="true">
        <path fill="#39dace" d="M20 1 37 11 20 21 3 11Z" />
        <path fill="#5cbaff" d="M3 16 20 26 37 16V22L20 32 3 22Z" />
        <path fill="#497dff" d="M3 26 20 36 37 26V30L20 40 3 30Z" />
        <path fill="#073c60" d="M20 7 27 11 20 15 13 11Z" />
      </svg>
      <span>
        Replic<span>AI</span> <em>Lab</em>
      </span>
    </span>
  )
}

// A projected, twisted torus. This illustration encodes no research measurements.
export function Manifold() {
  const ref = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const c = ref.current!,
      g = c.getContext('2d')
    if (!g) return
    const draw = () => {
      const w = c.clientWidth,
        h = c.clientHeight
      if (!w || !h) return
      const pixel = Math.min(2, devicePixelRatio || 1)
      c.width = w * pixel
      c.height = h * pixel
      g.scale(pixel, pixel)
      const s = Math.min(w / 4.05, h / 3.37)
      g.translate(w * 0.505, h * 0.49)
      const tau = Math.PI * 2
      const point = (u: number, v: number) => {
        const twist = u * 1.5 + 0.55
        const a = 0.53 * Math.cos(v),
          b = 0.19 * Math.sin(v)
        const r = 1 + 0.13 * Math.cos(3 * u) + a * Math.cos(twist) - b * Math.sin(twist)
        const x = r * Math.cos(u),
          y = r * Math.sin(u),
          z = 0.29 * Math.sin(3 * u + 0.5) + a * Math.sin(twist) + b * Math.cos(twist)
        const yy = y * 0.66 + z * 0.76
        return { x: (x * 0.94 + yy * 0.34) * s, y: (-x * 0.34 + yy * 0.94) * s, z: y * 0.76 - z * 0.66 }
      }
      g.globalCompositeOperation = 'lighter'
      for (let j = 0; j < 94; j++) {
        const v = (j * tau) / 94
        for (let i = 0; i < 160; i++) {
          const u = (i * tau) / 160,
            p = point(u, v),
            q = point(u + tau / 160, v)
          const color = 198 + 30 * Math.cos(u - 1.4) + 8 * Math.sin(v)
          const fade = 0.55 + 0.45 * Math.sin(v + 0.4)
          const k = 0.54 + p.z * 0.28
          g.beginPath()
          g.moveTo(p.x, p.y)
          g.lineTo(q.x, q.y)
          g.lineWidth = 0.74
          g.strokeStyle = 'hsla(' + color + ',95%,58%,' + (0.08 + k * fade * 0.56) + ')'
          g.stroke()
          if (i % 2 === 0 && j % 2 === 0) {
            g.beginPath()
            g.arc(p.x, p.y, 0.43 + Math.max(k, 0) * 0.8, 0, tau)
            g.fillStyle = 'hsla(' + color + ',100%,73%,' + (0.22 + fade * 0.6) + ')'
            g.fill()
          }
        }
      }
      for (let i = 0; i < 1350; i++) {
        const t = i * 2.39996,
          r = Math.sqrt(i / 1350)
        g.fillStyle = 'rgba(110,213,255,' + (0.13 + 0.42 * Math.pow(Math.cos(t * 3), 6)) + ')'
        g.beginPath()
        g.arc(w * 0.56 * r * Math.cos(t), h * 0.57 * r * Math.sin(t), i % 17 ? 0.55 : 1.32, 0, tau)
        g.fill()
      }
    }
    const observer = new ResizeObserver(draw)
    observer.observe(c)
    return () => observer.disconnect()
  }, [])
  return <canvas className="manifold" ref={ref} aria-hidden="true" />
}

export function ThemeButton({ theme, toggle }: { theme: string; toggle: () => void }) {
  return (
    <button
      type="button"
      className="utility"
      title="Change theme"
      aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`}
      onClick={toggle}
    >
      {theme === 'dark' ? <Sun /> : <Moon />}
    </button>
  )
}

type AuthProps = {
  theme: string
  toggle: () => void
  busy: boolean
  message: string
  clear: () => void
  submit: (action: 'register' | 'login', email: string, password: string) => void
}
export function Access({ theme, toggle, busy, message, clear, submit }: AuthProps) {
  const [visible, reveal] = useState(false),
    [register, mode] = useState(false)
  const [email, setEmail] = useState(''),
    [password, setPassword] = useState('')
  const send = (signUp: boolean) => submit(signUp ? 'register' : 'login', email.trim(), password)
  return (
    <main className="access">
      <section className="splash">
        <Brand />
        <div className="specimen">
          <i />
          <i />
          <i />
          <i />
          <Manifold />
        </div>
        <div className="manifesto">
          <p className="kicker">The intelligent research laboratory</p>
          <h1>
            From paper to <span>evidence.</span>
          </h1>
          <p>
            Trace claims to their sources, reproduce experiments and review the evidence in one workspace.
          </p>
        </div>
      </section>
      <section className="gateway">
        <ThemeButton theme={theme} toggle={toggle} />
        <form
          noValidate
          onSubmit={(e) => {
            e.preventDefault()
            send(register)
          }}
        >
          <div className="accessEmblem">
            <Brand />
          </div>
          <h2>{register ? 'Create your account' : 'Welcome back'}</h2>
          <p>
            {register ? 'Set up a local account for your research.' : 'Sign in to your research workspace.'}
          </p>
          <label htmlFor="email">Email</label>
          <div className="fieldGlyph">
            <Mail />
            <input
              id="email"
              type="email"
              autoComplete="username"
              required
              placeholder="you@university.edu"
              value={email}
              onChange={(e) => {
                setEmail(e.target.value)
                clear()
              }}
            />
          </div>
          <label htmlFor="password">Password</label>
          <div className="fieldGlyph">
            <LockKeyhole />
            <input
              id="password"
              type={visible ? 'text' : 'password'}
              autoComplete={register ? 'new-password' : 'current-password'}
              value={password}
              onChange={(e) => {
                setPassword(e.target.value)
                clear()
              }}
              maxLength={200}
              required
              placeholder={register ? 'At least 12 characters' : 'Enter your password'}
            />
            <button
              type="button"
              className="utility"
              aria-label={visible ? 'Hide password' : 'Show password'}
              onClick={() => reveal(!visible)}
            >
              {visible ? <EyeOff /> : <Eye />}
            </button>
          </div>
          {register && <small>Use 12 to 200 characters.</small>}
          {message && (
            <p role="alert" className="error">
              {message}
            </p>
          )}
          <button className="primarySign" disabled={busy}>
            {busy ? 'Connecting…' : register ? 'Create account' : 'Sign in'} <ArrowRight size={18} />
          </button>
          <div className="changeAccess">
            {register ? 'Already have an account?' : 'New to ReplicAI?'}{' '}
            <button
              type="button"
              className="textButton"
              disabled={busy}
              onClick={() => {
                clear()
                mode(!register)
                if (!register) send(true)
              }}
            >
              {register ? 'Sign in' : 'Create account'}
            </button>
          </div>
        </form>
        <small className="accessBottom">
          <LockKeyhole size={13} /> Local account · Private research workspace
        </small>
      </section>
    </main>
  )
}
