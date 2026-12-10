import { createFileRoute, Link } from '@tanstack/react-router'
import { PublicFooter } from '@/features/landing'
import { legal } from '@/shared/copy'
import { Logo } from '@/shared/ui'

/** TODO(open-question): texto final depende de validação jurídica. */
function PrivacyPage() {
  return (
    <>
      <header className="mx-auto w-full max-w-3xl px-5 py-5">
        <Link to="/">
          <Logo />
        </Link>
      </header>
      <main className="mx-auto flex w-full max-w-3xl flex-col gap-4 px-5 pb-16 text-ink-2">
        <h1 className="text-3xl text-ink">Política de privacidade</h1>
        <p className="font-medium text-ink">{legal.privacyPromise}</p>
        <p>
          O que você registra no Órbita — ciclo, dor, sintomas, humor, medicação e notas — é dado
          pessoal sensível. Guardamos esses dados em servidor, criptografados, e usamos só para o
          seu acompanhamento dentro do app.
        </p>
        <h2 className="pt-2 text-xl text-ink">O que o Órbita não faz</h2>
        <ul className="list-disc pl-5">
          <li>Não vende nem compartilha seus dados com terceiros.</li>
          <li>Não exibe anúncios.</li>
          <li>Não usa SDK de publicidade, pixel de marketing nem analytics de terceiros.</li>
        </ul>
        <h2 className="pt-2 text-xl text-ink">Pesquisa</h2>
        <p>
          Participar da pesquisa é opcional e você liga e desliga quando quiser, nas configurações.
          Os dados de pesquisa saem sem nome, sem e-mail e sem notas, com faixa etária no lugar do
          ano de nascimento e um identificador que não volta para você.
        </p>
        <h2 className="pt-2 text-xl text-ink">Seus direitos</h2>
        <p>
          Você pode exportar tudo o que registrou e apagar sua conta a qualquer momento, pelas
          configurações. Apagar a conta remove seus dados dos nossos bancos.
        </p>
        <p className="rounded-md bg-primary-soft p-3 text-sm">
          Texto placeholder, em validação jurídica. TODO(open-question).
        </p>
      </main>
      <PublicFooter />
    </>
  )
}

export const Route = createFileRoute('/(public)/privacidade')({ component: PrivacyPage })
