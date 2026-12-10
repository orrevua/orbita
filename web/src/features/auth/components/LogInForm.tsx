import { zodResolver } from '@hookform/resolvers/zod'
import { useForm } from 'react-hook-form'
import { ApiError } from '@/shared/api/fetcher'
import { authCopy, common } from '@/shared/copy'
import { Button, ErrorMessage, Field, TextInput } from '@/shared/ui'
import { useLogInMutation } from '../hooks'
import { logInSchema, type LogInValues } from '../schemas'

export function LogInForm() {
  const mutation = useLogInMutation()
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LogInValues>({ resolver: zodResolver(logInSchema) })

  const copy = authCopy.logIn
  return (
    <form
      noValidate
      className="flex flex-col gap-4"
      onSubmit={handleSubmit((values) => mutation.mutate({ data: values }))}
    >
      <Field label={copy.emailLabel} error={errors.email?.message}>
        {({ id, describedBy }) => (
          <TextInput
            id={id}
            type="email"
            inputMode="email"
            aria-describedby={describedBy}
            autoComplete="email"
            {...register('email')}
          />
        )}
      </Field>
      <Field label={copy.passwordLabel} error={errors.password?.message}>
        {({ id, describedBy }) => (
          <TextInput
            id={id}
            type="password"
            aria-describedby={describedBy}
            autoComplete="current-password"
            {...register('password')}
          />
        )}
      </Field>
      {mutation.error ? (
        <ErrorMessage>
          {mutation.error instanceof ApiError ? mutation.error.message : common.genericError}
        </ErrorMessage>
      ) : null}
      <Button type="submit" size="full" disabled={mutation.isPending}>
        {mutation.isPending ? common.saving : copy.submit}
      </Button>
    </form>
  )
}
