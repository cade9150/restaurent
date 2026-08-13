-- Run this in: Supabase Dashboard -> SQL Editor -> New query -> Run
-- It creates the orders table, enables Row Level Security,
-- and lets the anon key (used by the app) read + insert orders.

create table if not exists public.orders (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  customer text not null,
  food text not null,
  food_name text not null,
  emoji text,
  price numeric(8, 2) not null,
  quantity integer not null default 1,
  total numeric(8, 2) not null,
  message text default ''
);

alter table public.orders enable row level security;

drop policy if exists "anon can view orders" on public.orders;
create policy "anon can view orders"
  on public.orders for select
  to anon
  using (true);

drop policy if exists "anon can create orders" on public.orders;
create policy "anon can create orders"
  on public.orders for insert
  to anon
  with check (true);