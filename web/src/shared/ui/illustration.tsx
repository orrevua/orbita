import { cn } from '../lib/cn'

/**
 * Ilustração da marca, servida de `public/img/`. Largura e altura vão no HTML
 * para o navegador reservar o espaço antes de baixar: sem isso a página pula.
 */
export function Illustration({
  src,
  width,
  height,
  alt = '',
  className,
  eager = false,
}: {
  src: string
  width: number
  height: number
  /** Vazio marca a imagem como decorativa: o leitor de tela pula. */
  alt?: string
  className?: string
  eager?: boolean
}) {
  return (
    <img
      src={`/img/${src}`}
      width={width}
      height={height}
      alt={alt}
      loading={eager ? 'eager' : 'lazy'}
      decoding="async"
      // `min-w-0` porque como item de flex a imagem não encolhe abaixo da
      // largura natural, e aí vaza a tela em larguras intermediárias.
      className={cn('h-auto min-w-0 max-w-full select-none', className)}
    />
  )
}
