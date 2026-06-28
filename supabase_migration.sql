-- Create the conversations table in Supabase
-- Run this in your Supabase SQL Editor (Dashboard > SQL Editor > New Query)

create table if not exists conversations (
  id bigint generated always as identity primary key,
  conversation_id text unique not null,
  customer_id text not null,
  channel text not null default 'rest',
  messages jsonb not null default '[]'::jsonb,
  started_at timestamptz not null default now(),
  active boolean not null default true,
  csat_score real,
  feedback_comment text,
  created_at timestamptz not null default now()
);

-- Index for listing by customer
create index if not exists idx_conversations_customer_id on conversations (customer_id);

-- Enable Row Level Security (optional — disable if using service role key)
-- alter table conversations enable row level security;
