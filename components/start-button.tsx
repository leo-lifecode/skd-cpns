'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Loader2, Play } from 'lucide-react';
import { BlockingOverlay } from '@/components/page-loading';
import { Button } from '@/components/ui/button';

export function StartButton({ resume = false }: { resume?: boolean }) {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function start() {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch('/api/attempts', { method: 'POST' });
      const json = await res.json().catch(() => ({}));
      if (!res.ok || !json.id) {
        setError(json.error ?? 'Gagal memulai try out. Coba lagi.');
        setLoading(false);
        return;
      }
      router.push(`/tryout/${json.id}`); // loading tetap tampil sampai halaman ujian terbuka
    } catch {
      setError('Tidak dapat terhubung ke server. Periksa koneksi internet.');
      setLoading(false);
    }
  }

  return (
    <div>
      <Button size="lg" onClick={start} disabled={loading} className="w-full sm:w-auto">
        {loading ? <Loader2 className="h-5 w-5 animate-spin" aria-hidden /> : <Play className="h-5 w-5" aria-hidden />}
        {loading ? 'Menyiapkan soal...' : resume ? 'Lanjutkan try out' : 'Ayo mulai try out'}
      </Button>
      {error && (
        <p role="alert" className="mt-3 text-sm text-danger">
          {error}
        </p>
      )}
      {loading && <BlockingOverlay label={resume ? 'Membuka kembali ujianmu...' : 'Menyusun 110 soal untukmu...'} hint="Soal yang pernah salah ikut dimasukkan. Mohon tunggu sebentar." />}
    </div>
  );
}
