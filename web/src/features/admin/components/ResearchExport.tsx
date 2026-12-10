import { adminCopy } from '@/shared/copy'
import { Button, Card, CardTitle } from '@/shared/ui'

/** O CSV sai do servidor já pseudonimizado; aqui só disparamos o download. */
export function ResearchExport() {
  const base = import.meta.env.VITE_API_URL ?? ''

  return (
    <Card className="flex flex-col gap-3">
      <div>
        <CardTitle>{adminCopy.researchExport}</CardTitle>
        <p className="text-sm text-muted">{adminCopy.researchHint}</p>
      </div>
      <Button
        variant="secondary"
        size="full"
        onClick={() => {
          window.location.href = `${base}/api/v1/admin/research-export.csv`
        }}
      >
        {adminCopy.researchExport}
      </Button>
    </Card>
  )
}
