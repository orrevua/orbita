import { createFileRoute, Link } from '@tanstack/react-router'
import { PublicFooter } from '@/features/landing'
import { legal } from '@/shared/copy'
import { Logo } from '@/shared/ui'

/** TODO(open-question): texto final depende de validação jurídica. */
function TermsPage() {
  return (
    <>
      <header className="mx-auto w-full max-w-3xl px-5 py-5">
        <Link to="/">
          <Logo />
        </Link>
      </header>
      <main className="mx-auto flex w-full max-w-3xl flex-col gap-4 px-5 pb-16 text-ink-2">
        <h1 className="text-3xl text-ink">Termos de uso</h1>
        <p>
          O Órbita é uma ferramenta de registro e acompanhamento. Ele organiza o que você anota e
          transforma isso em insights e relatórios para levar à consulta.
        </p>
        <p className="font-medium text-ink">{legal.medicalDisclaimer}</p>
        <h2 className="pt-2 text-xl text-ink">Sua conta</h2>
        <p>
          Você é responsável por manter sua senha em segurança. Pode encerrar a conta quando quiser,
          e nesse caso apagamos seus dados.
        </p>
        <h2 className="pt-2 text-xl text-ink">Assinatura e relatório avulso</h2>
        <p>
          O plano gratuito inclui todas as etapas da vida e o registro completo. A assinatura e o
          relatório avulso são cobrados por um serviço de pagamento, em checkout hospedado: o Órbita
          nunca recebe nem guarda dados do seu cartão.
        </p>
        <p className="rounded-md bg-primary-soft p-3 text-sm">
          Texto placeholder, em validação jurídica. TODO(open-question).
        </p>
      </main>
      <PublicFooter />
    </>
  )
}

export const Route = createFileRoute('/(public)/termos')({ component: TermsPage })
