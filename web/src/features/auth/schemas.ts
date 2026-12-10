import { z } from 'zod'
import { authCopy } from '@/shared/copy'

export const signUpSchema = z.object({
  display_name: z.string().trim().min(1, authCopy.errors.nameRequired).max(80),
  email: z.string().email(authCopy.errors.emailInvalid),
  password: z.string().min(8, authCopy.errors.passwordShort).max(128),
})

export const logInSchema = z.object({
  email: z.string().email(authCopy.errors.emailInvalid),
  password: z.string().min(1, authCopy.errors.passwordShort),
})

export type SignUpValues = z.infer<typeof signUpSchema>
export type LogInValues = z.infer<typeof logInSchema>
