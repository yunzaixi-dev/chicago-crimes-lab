import type { ReactNode } from 'react'

type ShellProps = {
  children: ReactNode
}

export function Shell({ children }: ShellProps) {
  return (
    <div className="app-shell">
      {children}
      <footer className="footer-note">2026 数据库系统实践 26 小组</footer>
    </div>
  )
}
