'use server';

import { redirect } from 'next/navigation';
import { createClient } from '@/lib/supabase/server';

export async function login(formData: FormData) {
  const email = String(formData.get('email') ?? '').trim();
  const password = String(formData.get('password') ?? '');
  if (!email || !password) redirect('/login?error=' + encodeURIComponent('Isi email dan kata sandi.') + '&t=' + Date.now());

  const supabase = createClient();
  const { error } = await supabase.auth.signInWithPassword({ email, password });
  if (error) redirect('/login?error=' + encodeURIComponent('Email atau kata sandi salah.') + '&t=' + Date.now());
  redirect('/');
}

export async function signup(formData: FormData) {
  const name = String(formData.get('name') ?? '').trim();
  const email = String(formData.get('email') ?? '').trim();
  const password = String(formData.get('password') ?? '');

  if (!name || !email) redirect('/daftar?error=' + encodeURIComponent('Isi nama dan email.') + '&t=' + Date.now());
  if (password.length < 6) redirect('/daftar?error=' + encodeURIComponent('Kata sandi minimal 6 karakter.') + '&t=' + Date.now());

  const supabase = createClient();
  const { data, error } = await supabase.auth.signUp({ email, password, options: { data: { name } } });
  if (error) {
    const msg = /already|registered/i.test(error.message) ? 'Email sudah terdaftar. Silakan masuk.' : error.message;
    redirect('/daftar?error=' + encodeURIComponent(msg) + '&t=' + Date.now());
  }
  if (!data.session) {
    redirect('/login?info=' + encodeURIComponent('Akun dibuat. Cek email untuk konfirmasi, lalu masuk.'));
  }
  redirect('/');
}

export async function logout() {
  const supabase = createClient();
  await supabase.auth.signOut();
  redirect('/login');
}
