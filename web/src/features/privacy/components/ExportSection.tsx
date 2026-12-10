import { useExportDownload } from '../hooks'
import { privacyAccountCopy } from '@/shared/copy'
import { Button, Card, CardTitle, ErrorMessage } from '@/shared/ui'

export function ExportSection() {
  const { download, pending, failed } = useExportDownload()

  return (
    <Card className="flex flex-col gap-3">
      <div>
        <CardTitle>{privacyAccountCopy.exportTitle}</CardTitle>
        <p className="text-sm text-muted">{privacyAccountCopy.exportDescription}</p>
      </div>
      <Button variant="secondary" size="full" disabled={pending} onClick={() => void download()}>
        {pending ? privacyAccountCopy.exportPending : privacyAccountCopy.exportAction}
      </Button>
      {failed ? <ErrorMessage>{privacyAccountCopy.error}</ErrorMessage> : null}
    </Card>
  )
}
