import { Link } from '@tanstack/react-router'
import { landingCopy } from '@/shared/copy'
import { Button, Card, CardTitle, Logo } from '@/shared/ui'
import { PublicFooter } from './PublicFooter'

function PlanCard({
  name,
  price,
  items,
  cta,
  highlight,
}: {
  name: string
  price: string
  items: readonly string[]
  cta?: string
  highlight?: boolean
}) {
  return (
    <Card className={highlight ? 'border-primary' : undefined}>
      <CardTitle>{name}</CardTitle>
      <p className="py-2 font-title text-2xl font-extrabold text-primary">{price}</p>
      <ul className="flex list-disc flex-col gap-1 pl-5 text-sm text-ink-2">
        {items.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
      {cta ? (
        <Link to="/criar-conta" className="mt-4 block">
          <Button size="full" variant={highlight ? 'primary' : 'secondary'}>
            {cta}
          </Button>
        </Link>
      ) : null}
    </Card>
  )
}

export function PlansPage() {
  const copy = landingCopy.plans
  return (
    <>
      <header className="mx-auto flex w-full max-w-5xl items-center justify-between px-5 py-5">
        <Link to="/">
          <Logo />
        </Link>
      </header>
      <main className="mx-auto flex w-full max-w-5xl flex-col gap-6 px-5 pb-16">
        <h1 className="text-3xl text-ink">{copy.title}</h1>
        <p className="text-ink-2">{copy.subtitle}</p>
        <div className="grid gap-4 md:grid-cols-3">
          <PlanCard name={copy.free.name} price={copy.free.price} items={copy.free.items} />
          <PlanCard
            name={copy.plus.name}
            // TODO(open-question): preço real depende do teste Van Westendorp.
            price={`R$ — ${copy.plus.priceNote}`}
            items={copy.plus.items}
            cta={copy.plus.cta}
            highlight
          />
          <PlanCard
            name={copy.oneOff.name}
            price="R$ —"
            items={copy.oneOff.items}
            cta={copy.oneOff.cta}
          />
        </div>
        <p className="text-sm text-muted">{copy.note}</p>
      </main>
      <PublicFooter />
    </>
  )
}
