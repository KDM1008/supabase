# Supabase + Python Notes App

Connected to Supabase project `supabase-python-app` (`xtbiqjbqweagxigxvixx`, region `ap-south-1`).

## What's Included

- **Database table (`public.notes`)** with `bigint` identity primary key, `user_id` foreign key to `auth.users(id)`, `updated_at` trigger, and index on `user_id` — tracked in [0001_create_notes_table_and_rls.sql](supabase/migrations/0001_create_notes_table_and_rls.sql).
- **Row Level Security (RLS)** enabled on `public.notes`:
  - `anon` and `public` privileges revoked; `authenticated` granted `SELECT, INSERT, UPDATE, DELETE`.
  - Per-operation policies (`SELECT`, `INSERT`, `UPDATE`, `DELETE`) restricted `to authenticated` using `(select auth.uid()) = user_id` (with both `USING` and `WITH CHECK` on `UPDATE`).
- **Python client & login CLI**:
  - [notes_client.py](notes_client.py) — `NotesClient` wrapping `supabase-py` (`sign_up`, `sign_in`, `sign_out`, `current_user`, and CRUD on `public.notes`).
  - [main.py](main.py) — interactive CLI for signing up, logging in, and managing notes.

> Storage, Realtime, and Vector Search were intentionally omitted since they are not needed for this setup.

## Setup & Run

1. Create/activate the virtual environment and install pinned dependencies:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Ensure `.env` has your project values (see `.env.example`):

   ```dotenv
   SUPABASE_URL=https://xtbiqjbqweagxigxvixx.supabase.co
   SUPABASE_PUBLISHABLE_KEY=<your-publishable-key>
   ```

3. Run the interactive CLI:

   ```powershell
   .\.venv\Scripts\python.exe main.py
   ```
