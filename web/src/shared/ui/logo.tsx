import { cn } from '../lib/cn'

export function Logo({ className, negative = false }: { className?: string; negative?: boolean }) {
  return (
    <img
      src="/img/logo.webp"
      width={236}
      height={96}
      alt="Órbita"
      // O logo é a primeira coisa visível em toda tela: nunca adiado.
      loading="eager"
      decoding="async"
      // `self-start` porque dentro de um flex em coluna a imagem esticaria à
      // largura do container e deformaria a marca.
      // A marca é vermelha sobre fundo claro; no rodapé escuro ela inverte.
      className={cn(
        'h-8 w-auto select-none self-start',
        negative && 'brightness-0 invert',
        className,
      )}
    />
  )
}
