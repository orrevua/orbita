import { createFileRoute } from '@tanstack/react-router'
import { PlansPage } from '@/features/landing'

export const Route = createFileRoute('/(public)/planos')({ component: PlansPage })
