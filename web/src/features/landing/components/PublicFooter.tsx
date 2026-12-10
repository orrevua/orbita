import { Link } from '@tanstack/react-router'
import { landingCopy, legal } from '@/shared/copy'
import { Logo } from '@/shared/ui'

export function PublicFooter() {
  return (
    <footer className="bg-ink px-5 py-10 text-cream">
      <div className="mx-auto flex w-full max-w-5xl flex-col gap-4">
        <Logo negative />
        <p className="max-w-xl text-sm text-cream/80">{legal.privacyPromise}</p>
        <nav className="flex flex-wrap gap-4 text-sm">
          <Link to="/planos" className="underline">
            {landingCopy.footer.plans}
          </Link>
          <Link to="/privacidade" className="underline">
            {landingCopy.footer.privacy}
          </Link>
          <Link to="/termos" className="underline">
            {landingCopy.footer.terms}
          </Link>
        </nav>
        <p className="text-xs text-cream/70">{landingCopy.footer.madeIn}</p>
      </div>
    </footer>
  )
}
