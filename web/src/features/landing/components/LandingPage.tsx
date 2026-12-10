// ref: protótipo (landing) + docs/refs/ilustracao-hero.webp
import { Link } from '@tanstack/react-router'
import { landingCopy, legal } from '@/shared/copy'
import { Button, Card, Logo } from '@/shared/ui'
import { HeroIllustration } from './HeroIllustration'
import { PublicFooter } from './PublicFooter'

export function LandingPage() {
  return (
    <>
      <header className="mx-auto flex w-full max-w-5xl items-center justify-between px-5 py-5">
        <Logo />
        <nav className="flex items-center gap-3">
          <Link to="/planos" className="text-sm font-medium text-ink underline">
            {landingCopy.footer.plans}
          </Link>
          <Link to="/entrar">
            <Button variant="secondary" size="sm">
              {landingCopy.hero.secondaryCta}
            </Button>
          </Link>
        </nav>
      </header>

      <main className="mx-auto flex w-full max-w-5xl flex-col gap-16 px-5 pb-16">
        <section className="flex flex-col gap-6 md:flex-row md:items-center">
          <div className="flex flex-1 flex-col gap-4">
            <h1 className="text-4xl leading-tight text-primary md:text-5xl">
              {landingCopy.hero.title}
            </h1>
            <p className="text-lg text-ink-2">{landingCopy.hero.subtitle}</p>
            <div className="flex flex-wrap gap-3">
              <Link to="/criar-conta">
                <Button>{landingCopy.hero.cta}</Button>
              </Link>
              <Link to="/planos">
                <Button variant="secondary">{landingCopy.report.cta}</Button>
              </Link>
            </div>
            <p className="text-sm text-muted">{legal.privacyPromise}</p>
          </div>
          <HeroIllustration className="flex-1" />
        </section>

        <section className="flex flex-col gap-3">
          <h2 className="text-2xl text-ink">{landingCopy.problem.title}</h2>
          <p className="max-w-2xl text-ink-2">{landingCopy.problem.body}</p>
        </section>

        <section className="flex flex-col gap-4">
          <h2 className="text-2xl text-ink">{landingCopy.research.title}</h2>
          <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {landingCopy.research.stats.map((stat) => (
              <li key={stat.label}>
                <Card className="h-full">
                  <p className="font-title text-3xl font-extrabold text-primary">{stat.value}</p>
                  <p className="text-sm text-ink-2">{stat.label}</p>
                </Card>
              </li>
            ))}
          </ul>
          <p className="text-xs text-muted">{landingCopy.research.note}</p>
        </section>

        <section className="flex flex-col gap-4">
          <h2 className="text-2xl text-ink">{landingCopy.pillars.title}</h2>
          <ul className="grid gap-3 sm:grid-cols-2">
            {landingCopy.pillars.items.map((item) => (
              <li key={item.title}>
                <Card className="h-full">
                  <h3 className="text-lg text-ink">{item.title}</h3>
                  <p className="text-sm text-ink-2">{item.body}</p>
                </Card>
              </li>
            ))}
          </ul>
        </section>

        <section className="flex flex-col gap-4 rounded-xl bg-lilac-bg p-6">
          <h2 className="text-2xl text-lilac">{landingCopy.report.title}</h2>
          <p className="max-w-2xl text-ink-2">{landingCopy.report.body}</p>
          {/* TODO(asset:tela-06.png): imagem da seção quando o original chegar em docs/refs/. */}
          <Link to="/criar-conta" className="self-start">
            <Button>{landingCopy.hero.cta}</Button>
          </Link>
        </section>
      </main>

      <PublicFooter />
    </>
  )
}
