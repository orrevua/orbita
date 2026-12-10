import { zodResolver } from '@hookform/resolvers/zod'
import { useForm } from 'react-hook-form'
import { ApiError } from '@/shared/api/fetcher'
import { authCopy, common } from '@/shared/copy'
import { Button, ErrorMessage, Field, TextInput } from '@/shared/ui'
import { useSignUpMutation } from '../hooks'
import { signUpSchema, type SignUpValues } from '../schemas'

export function SignUpForm() {
  const mutation = useSignUpMutation()
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<SignUpValues>({ resolver: zodResolver(signUpSchema) })

  const copy = authCopy.signUp
  return (
    <form
      noValidate
      className="flex flex-col gap-4"
      onSubmit={handleSubmit((values) => mutation.mutate({ data: values }))}
    >
      <Field label={copy.nameLabel} hint={copy.nameHint} error={errors.display_name?.message}>
        {({ id, describedBy }) => (
          <TextInput
            id={id}
            aria-describedby={describedBy}
            autoComplete="nickname"
            {...register('display_name')}
          />
        )}
      </Field>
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
      <Field label={copy.passwordLabel} hint={copy.passwordHint} error={errors.password?.message}>
        {({ id, describedBy }) => (
          <TextInput
            id={id}
            type="password"
            aria-describedby={describedBy}
            autoComplete="new-password"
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
