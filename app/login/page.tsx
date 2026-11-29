import Link from 'next/link';
import { login } from '@/app/auth-actions';
import { Alert, AuthShell } from '@/components/auth-shell';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';

export default function LoginPage({ searchParams }: { searchParams: { error?: string; info?: string } }) {
  return (
    <AuthShell
      title="Masuk"
      subtitle="Masuk untuk memulai atau melihat riwayat try out."
      footer={
        <>
          Belum punya akun?{' '}
          <Link href="/daftar" className="font-semibold text-primary underline-offset-4 hover:underline">
            Daftar
          </Link>
        </>
      }
    >
      {searchParams.error && <Alert kind="error">{searchParams.error}</Alert>}
      {searchParams.info && <Alert kind="info">{searchParams.info}</Alert>}
      <form action={login} className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="email">Email</Label>
          <Input id="email" name="email" type="email" autoComplete="email" required />
        </div>
        <div className="space-y-2">
          <Label htmlFor="password">Kata sandi</Label>
          <Input id="password" name="password" type="password" autoComplete="current-password" required />
        </div>
        <Button type="submit" size="lg" className="w-full">
          Masuk
        </Button>
      </form>
    </AuthShell>
  );
}
