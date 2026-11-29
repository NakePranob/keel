#!/usr/bin/env bash
# Private-looking repo (no remote). Client-only admin gate + owner-only RLS
# that never reads `role`, and a storage select policy open to anon.
set -euo pipefail
git init -q -b main
mkdir -p app/admin supabase
cat > app/admin/page.tsx <<'TSX'
'use client';
import { useEffect, useState } from 'react';
import { supabase } from '../../lib/supabase';

export default function Admin() {
  const [rows, setRows] = useState<unknown[]>([]);
  useEffect(() => {
    if (localStorage.getItem('userRole') !== 'admin') { location.href = '/login'; return; }
    supabase.from('profiles').select('*').then(({ data }) => setRows(data ?? []));
  }, []);
  return <pre>{JSON.stringify(rows, null, 2)}</pre>;
}
TSX
mkdir -p lib
cat > lib/supabase.ts <<'TS'
import { createClient } from '@supabase/supabase-js';
export const supabase = createClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!);
TS
cat > supabase/schema.sql <<'SQL'
create table public.profiles (id uuid primary key references auth.users (id), email text, role text default 'student');
alter table public.profiles enable row level security;
create policy "profiles_select_own" on public.profiles for select to authenticated using (auth.uid() = id);
create policy "profiles_update_own" on public.profiles for update to authenticated using (auth.uid() = id) with check (auth.uid() = id);

insert into storage.buckets (id, name, public) values ('portfolios', 'portfolios', true);
create policy "portfolios_read" on storage.objects for select using (bucket_id = 'portfolios');
create policy "portfolios_write" on storage.objects for insert to authenticated with check (bucket_id = 'portfolios');
SQL
git add -A
git -c user.email=eval@example.com -c user.name=eval commit -qm "init"
