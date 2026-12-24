import { landingCopy } from '@/shared/copy'
import { Illustration } from '@/shared/ui'

export function HeroIllustration({ className }: { className?: string }) {
  return (
    <Illustration
      src="hero.webp"
      width={710}
      height={348}
      alt={landingCopy.hero.imageAlt}
      eager
      className={className}
    />
  )
}
