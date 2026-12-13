-- Learn Nice progress sync. Run once in the Supabase SQL editor (SQL Editor > New query > paste > Run).
-- Safe in the same project as Keyspark: its own table; the same sign-in works for both apps.
-- data holds places learned, the daily goal and counts, and the bookmark, as JSON.
create table if not exists public.learn_nice_state (
  user_id uuid primary key references auth.users (id) on delete cascade,
  data jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
alter table public.learn_nice_state enable row level security;
drop policy if exists "own learn nice state" on public.learn_nice_state;
create policy "own learn nice state" on public.learn_nice_state
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
