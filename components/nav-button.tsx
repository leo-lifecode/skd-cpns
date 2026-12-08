'use client';

import { useTransition } from 'react';
import { useRouter } from 'next/navigation';
import { Button, type ButtonProps } from '@/components/ui/button';
import { Spinner } from '@/components/spinner';

/** Tombol navigasi yang menampilkan spinner sampai halaman tujuan selesai dimuat. */
export function NavButton({ href, children, ...props }: Omit<ButtonProps, 'onClick' | 'asChild'> & { href: string }) {
  const router = useRouter();
  const [pending, startTransition] = useTransition();
  return (
    <Button
      type="button"
      {...props}
      disabled={pending || props.disabled}
      aria-busy={pending}
      onClick={() => startTransition(() => router.push(href))}
    >
      {pending && <Spinner />}
      {children}
    </Button>
  );
}
