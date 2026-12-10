import { createFileRoute, Link } from '@tanstack/react-router'
import { AuthLayout, SignUpForm } from '@/features/auth'
import { authCopy } from '@/shared/copy'
import { redirectIfSignedIn } from '@/shared/lib/guards'

function SignUpRoute() {
  return (
    <AuthLayout
      title={authCopy.signUp.title}
      subtitle={authCopy.signUp.subtitle}
      footer={
        <Link to="/entrar" className="font-medium text-primary underline">
          {authCopy.signUp.hasAccount}
        </Link>
      }
    >
      <SignUpForm />
    </AuthLayout>
  )
}

export const Route = createFileRoute('/(auth)/criar-conta')({
  beforeLoad: ({ context }) => redirectIfSignedIn(context.queryClient),
  component: SignUpRoute,
})
