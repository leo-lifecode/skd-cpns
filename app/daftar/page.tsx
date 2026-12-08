import Link from 'next/link';
import { signup } from '@/app/auth-actions';
import { Alert, AuthShell } from '@/components/auth-shell';
import { SubmitButton } from '@/components/submit-button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';

export default function DaftarPage({ searchParams }: { searchParams: { error?: string; t?: string } }) {
  return (
    <AuthShell
      title="Buat akun"
      subtitle="Cukup nama, email, dan kata sandi."
      footer={
        <>
          Sudah punya akun?{' '}
          <Link href="/login" className="font-semibold text-primary underline-offset-4 hover:underline">
            Masuk
          </Link>
        </>
      }
    >
      {searchParams.error && <Alert kind="error">{searchParams.error}</Alert>}
      <form action={signup} className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="name">Nama</Label>
          <Input id="name" name="name" autoComplete="name" required />
        </div>
        <div className="space-y-2">
          <Label htmlFor="email">Email</Label>
          <Input id="email" name="email" type="email" autoComplete="email" required />
        </div>
        <div className="space-y-2">
          <Label htmlFor="password">Kata sandi</Label>
          <Input id="password" name="password" type="password" autoComplete="new-password" minLength={6} required />
          <p className="text-xs text-muted-foreground">Minimal 6 karakter.</p>
        </div>
        <SubmitButton key={searchParams.t ?? 'awal'} size="lg" className="w-full" pendingText="Membuat akun...">Daftar</SubmitButton>
      </form>
    </AuthShell>
  );
}
