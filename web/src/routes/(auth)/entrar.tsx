import { createFileRoute, Link } from '@tanstack/react-router'
import { AuthLayout, LogInForm } from '@/features/auth'
import { authCopy } from '@/shared/copy'
import { redirectIfSignedIn } from '@/shared/lib/guards'

function LogInRoute() {
  return (
    <AuthLayout
      title={authCopy.logIn.title}
      subtitle={authCopy.logIn.subtitle}
      footer={
        <Link to="/criar-conta" className="font-medium text-primary underline">
          {authCopy.logIn.noAccount}
        </Link>
      }
    >
      <LogInForm />
    </AuthLayout>
  )
}

export const Route = createFileRoute('/(auth)/entrar')({
  beforeLoad: ({ context }) => redirectIfSignedIn(context.queryClient),
  component: LogInRoute,
})
