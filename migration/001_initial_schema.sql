-- DecisionOps initial schema for Supabase/PostgreSQL.
-- Idempotent: safe to re-run. Apply using Supabase SQL Editor or Supabase CLI.
create extension if not exists pgcrypto;

create table if not exists public.workspaces (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.workspace_members (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.workspaces(id) on delete cascade,
  auth_user_id uuid not null references auth.users(id) on delete cascade,
  role text not null default 'viewer' check (role in ('admin','editor','viewer')),
  created_at timestamptz not null default now(),
  unique (workspace_id, auth_user_id)
);

create table if not exists public.decision_packs (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.workspaces(id) on delete cascade,
  slug text not null,
  name text not null,
  domain text not null,
  description text not null default '',
  enabled boolean not null default true,
  created_at timestamptz not null default now(),
  unique (workspace_id, slug)
);

create table if not exists public.criteria_versions (
  id uuid primary key default gen_random_uuid(),
  pack_id uuid not null references public.decision_packs(id) on delete cascade,
  version integer not null check (version > 0),
  config jsonb not null default '{}'::jsonb,
  status text not null default 'draft' check (status in ('draft','published','archived')),
  created_at timestamptz not null default now(),
  unique (pack_id, version)
);

create table if not exists public.criteria_items (
  id uuid primary key default gen_random_uuid(),
  version_id uuid not null references public.criteria_versions(id) on delete cascade,
  key text not null,
  name text not null,
  description text not null default '',
  weight numeric(6,2) not null default 0 check (weight >= 0 and weight <= 100),
  required boolean not null default false,
  evaluator_type text not null default 'llm' check (evaluator_type in ('rule','numeric','llm','hybrid')),
  config jsonb not null default '{}'::jsonb,
  unique (version_id, key)
);

create table if not exists public.datasets (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.workspaces(id) on delete cascade,
  pack_id uuid references public.decision_packs(id) on delete set null,
  filename text not null,
  content_type text not null default 'text/csv',
  storage_path text,
  column_mapping jsonb not null default '{}'::jsonb,
  row_count integer not null default 0 check (row_count >= 0),
  retention_until timestamptz,
  deleted_at timestamptz,
  created_at timestamptz not null default now()
);

create table if not exists public.decision_runs (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.workspaces(id) on delete cascade,
  pack_id uuid not null references public.decision_packs(id) on delete restrict,
  criteria_version_id uuid references public.criteria_versions(id) on delete set null,
  dataset_id uuid references public.datasets(id) on delete set null,
  status text not null default 'queued' check (status in ('queued','running','completed','failed','cancelled')),
  provider text not null default 'mock',
  model_id text,
  prompt_version text,
  output_schema_version text,
  options jsonb not null default '{}'::jsonb,
  summary jsonb not null default '{}'::jsonb,
  error_message text,
  started_at timestamptz,
  completed_at timestamptz,
  created_at timestamptz not null default now()
);

create table if not exists public.decision_results (
  id uuid primary key default gen_random_uuid(),
  run_id uuid not null references public.decision_runs(id) on delete cascade,
  record_key text not null,
  decision text not null check (decision in ('YES','NO','HOLD')),
  score numeric(6,2) check (score is null or (score >= 0 and score <= 100)),
  confidence text not null default 'low' check (confidence in ('low','medium','high')),
  reasoning jsonb not null default '[]'::jsonb,
  suggestions jsonb not null default '[]'::jsonb,
  missing_information jsonb not null default '[]'::jsonb,
  evidence_refs jsonb not null default '[]'::jsonb,
  requires_human_review boolean not null default true,
  created_at timestamptz not null default now(),
  unique (run_id, record_key)
);

create table if not exists public.reviews (
  id uuid primary key default gen_random_uuid(),
  result_id uuid not null references public.decision_results(id) on delete cascade,
  reviewer_auth_user_id uuid references auth.users(id) on delete set null,
  human_verdict text not null check (human_verdict in ('ACCEPT','REJECT','NEEDS_CHANGES')),
  comment text not null default '',
  created_at timestamptz not null default now()
);

create table if not exists public.audit_logs (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.workspaces(id) on delete cascade,
  actor_auth_user_id uuid references auth.users(id) on delete set null,
  run_id uuid references public.decision_runs(id) on delete set null,
  event_type text not null,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create index if not exists idx_workspace_members_user on public.workspace_members(auth_user_id);
create index if not exists idx_decision_packs_workspace on public.decision_packs(workspace_id);
create index if not exists idx_criteria_versions_pack on public.criteria_versions(pack_id, version desc);
create index if not exists idx_datasets_workspace on public.datasets(workspace_id, created_at desc);
create index if not exists idx_decision_runs_workspace on public.decision_runs(workspace_id, created_at desc);
create index if not exists idx_decision_results_run on public.decision_results(run_id);
create index if not exists idx_reviews_result on public.reviews(result_id, created_at desc);
create index if not exists idx_audit_logs_workspace on public.audit_logs(workspace_id, created_at desc);

-- RLS is enabled. Policies are intentionally not opened to anon/authenticated by default.
-- The production API must authenticate users and enforce workspace membership before querying.
alter table public.workspaces enable row level security;
alter table public.workspace_members enable row level security;
alter table public.decision_packs enable row level security;
alter table public.criteria_versions enable row level security;
alter table public.criteria_items enable row level security;
alter table public.datasets enable row level security;
alter table public.decision_runs enable row level security;
alter table public.decision_results enable row level security;
alter table public.reviews enable row level security;
alter table public.audit_logs enable row level security;
