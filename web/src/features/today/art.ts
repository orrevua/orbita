import type { TodayOutLifeStage } from '@/shared/api/generated/model'

type Art = { src: string; width: number; height: number }

const DEFAULT_ART: Art = { src: 'inicio.webp', width: 248, height: 192 }

// O protótipo troca a ilustração da tela Início na perimenopausa. As outras
// etapas usam a mesma arte: não há variante desenhada para cada uma.
const BY_STAGE: Partial<Record<NonNullable<TodayOutLifeStage>, Art>> = {
  perimenopause: { src: 'peri.webp', width: 232, height: 200 },
}

export function todayArt(lifeStage: TodayOutLifeStage): Art {
  return (lifeStage ? BY_STAGE[lifeStage] : undefined) ?? DEFAULT_ART
}
