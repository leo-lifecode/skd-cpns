'use client';

import { useEffect, useRef, useState } from 'react';
import { Button, type ButtonProps } from '@/components/ui/button';
import { Spinner } from '@/components/spinner';

/**
 * Tombol kirim form dengan animasi loading. Mendengarkan event submit pada form induknya,
 * jadi bisa dipakai pada form yang memakai Server Action. Beri `key` yang berubah
 * (mis. dari parameter error) agar keadaan loading kembali normal setelah halaman dimuat ulang.
 */
export function SubmitButton({ children, pendingText = 'Memproses...', ...props }: ButtonProps & { pendingText?: string }) {
  const ref = useRef<HTMLButtonElement>(null);
  const [pending, setPending] = useState(false);

  useEffect(() => {
    const form = ref.current?.form;
    if (!form) return;
    const onSubmit = () => setPending(true);
    form.addEventListener('submit', onSubmit);
    return () => form.removeEventListener('submit', onSubmit);
  }, []);

  return (
    <Button ref={ref} type="submit" {...props} disabled={pending || props.disabled} aria-busy={pending}>
      {pending && <Spinner />}
      {pending ? pendingText : children}
    </Button>
  );
}
