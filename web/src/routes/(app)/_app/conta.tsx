// ref: protótipo, tela "Você"
import { createFileRoute } from '@tanstack/react-router'
import { useLogOutMutation, useMe } from '@/features/auth'
import { ConsentSettings } from '@/features/consent'
import { DeleteAccountSection, ExportSection } from '@/features/privacy'
import {
  ConditionsSection,
  ContraceptionSection,
  LifeStageHistorySection,
  LifeStageSection,
  ModulesSection,
  useProfileQuery,
} from '@/features/profile'
import { authCopy, profileCopy } from '@/shared/copy'
import { Button, Card, CardTitle, Column, Illustration, Loading, PageColumns, PageHeader } from '@/shared/ui'

function AccountRoute() {
  const me = useMe()
  const profile = useProfileQuery()
  const logOut = useLogOutMutation()

  if (profile.isPending || !profile.data) return <Loading />
  const data = profile.data

  return (
    <>
      <PageHeader title={profileCopy.title} subtitle={profileCopy.subtitle}
        art={<Illustration src="voce.webp" width={224} height={208} className="w-24" />}
      />
      <PageColumns>
        <Column>
          <Card>
            <CardTitle>{me.data?.display_name ?? ''}</CardTitle>
            <p className="text-sm text-muted">{me.data?.email}</p>
          </Card>

          <LifeStageSection current={data.life_stage ?? null} />
          <LifeStageHistorySection />
          <ModulesSection
            fertilityEnabled={data.fertility_enabled}
            predictionsEnabled={data.predictions_enabled}
            showPredictionsToggle={data.life_stage === 'other'}
          />
          <ContraceptionSection current={data.contraception} />
        </Column>

        <Column>
          <ConditionsSection current={data.conditions} />
          <ConsentSettings />

          <section className="flex flex-col gap-4">
            <div>
              <h2 className="font-title text-lg font-bold">{profileCopy.privacySection.title}</h2>
              <p className="text-sm text-muted">{profileCopy.privacySection.description}</p>
            </div>
            <ExportSection />
            <DeleteAccountSection />
          </section>

          <Button variant="secondary" size="full" onClick={() => logOut.mutate()}>
            {authCopy.logOut}
          </Button>
        </Column>
      </PageColumns>
    </>
  )
}

export const Route = createFileRoute('/(app)/_app/conta')({ component: AccountRoute })
