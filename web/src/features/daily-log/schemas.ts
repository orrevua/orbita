import { z } from 'zod'

export const PAIN_MIN = 0
export const PAIN_MAX = 10

/**
 * Forma do registro no formulário. A validação de domínio é da API; aqui
 * ficamos só nos limites que o próprio input já tem.
 */
export const dailyLogSchema = z.object({
  bleeding: z.enum(['none', 'spotting', 'light', 'medium', 'heavy']).nullable(),
  pain_level: z.number().int().min(PAIN_MIN).max(PAIN_MAX).nullable(),
  pain_locations: z.array(z.string()),
  symptoms: z.array(z.object({ slug: z.string(), intensity: z.number().int().min(1).max(3) })),
  medications: z.array(
    z.object({ name: z.string().min(1).max(80), note: z.string().max(160).nullable() }),
  ),
  mood: z.enum(['calma', 'animada', 'irritada', 'triste', 'ansiosa', 'oscilante']).nullable(),
  energy: z.number().int().min(1).max(5).nullable(),
  libido: z.number().int().min(1).max(5).nullable(),
  sleep_hours: z.number().min(0).max(24).nullable(),
  sleep_quality: z.number().int().min(1).max(5).nullable(),
  notes: z.string().max(2000).nullable(),
})

export type DailyLogValues = z.infer<typeof dailyLogSchema>

export const emptyDailyLog: DailyLogValues = {
  bleeding: null,
  pain_level: null,
  pain_locations: [],
  symptoms: [],
  medications: [],
  mood: null,
  energy: null,
  libido: null,
  sleep_hours: null,
  sleep_quality: null,
  notes: null,
}
