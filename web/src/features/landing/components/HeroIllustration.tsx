import { landingCopy } from '@/shared/copy'
import { cn } from '@/shared/lib/cn'

/**
 * TODO(asset:ilustracao-hero.webp): placeholder até o original chegar em
 * `docs/refs/`. Quando chegar, gerar `web/src/assets/landing/hero.{avif,webp}`
 * nas larguras 640/1024/1600 e usar <picture> com `loading="eager"`.
 */
export function HeroIllustration({ className }: { className?: string }) {
  return (
    <div
      role="img"
      aria-label={landingCopy.hero.imageAlt}
      className={cn(
        'flex aspect-[4/3] items-center justify-center rounded-xl bg-primary-tint p-6',
        className,
      )}
    >
      <span className="text-center font-title text-lg font-bold text-primary">
        {landingCopy.hero.imageAlt}
      </span>
    </div>
  )
}
