# Quick Start: Supabase Setup

## Step 1: Create Supabase Project

1. Go to [supabase.com](https://supabase.com) and sign up/login
2. Click **New Project**
3. Fill in:
   - **Name**: `recruitment-agent`
   - **Database Password**: (choose a strong password, save it!)
   - **Region**: Choose nearest to you
   - **Pricing Plan**: Free
4. Click **Create new project**
5. Wait 1-2 minutes for setup

## Step 2: Get Database Connection String

1. Go to your project dashboard
2. Click **Settings** → **Database**
3. Scroll to **Connection String**
4. Copy the **URI** connection string
5. **Important**: Replace `postgresql://` with `postgresql+asyncpg://`

Example format:
```
postgresql+asyncpg://postgres:[YOUR-PASSWORD]@db.[PROJECT-REF].supabase.co:5432/postgres
```

## Step 3: Get Project Reference

You'll need the project reference for various Supabase operations:
- It's in the URL: `https://app.supabase.com/project/[PROJECT-REF]/...`
- Or in Settings → General → Project Reference

## Step 4: Deploy to Render

1. Go to [render.com](https://render.com)
2. Click **New** → **Web Service**
3. Connect to GitHub: `shrikantha123/recruitmentleadgen`
4. Render will detect `render.yaml` automatically
5. Click **Create Web Service**

## Step 5: Add Environment Variables in Render

After deployment, add these environment variables:

1. Go to your web service in Render
2. Click **Environment** tab
3. Add:
   - `DATABASE_URL`: Your Supabase connection string (with `postgresql+asyncpg://` prefix)
   - `APIFY_API_TOKEN`: Your Apify API key
   - `MINDCASE_API_KEY`: Your Mindcase API key
4. Click **Save Changes**
5. Click **Manual Deploy** → **Clear build cache & deploy**

## Step 6: Verify Deployment

After deployment completes:

1. Open your Render URL: `https://recruitment-agent.onrender.com`
2. Test health endpoint: `https://recruitment-agent.onrender.com/health`
3. Access frontend: `https://recruitment-agent.onrender.com/ui`
4. Check Supabase Table Editor to see tables created automatically

## Troubleshooting

### Connection Issues
- Verify `DATABASE_URL` has `postgresql+asyncpg://` prefix
- Check Supabase project is not paused
- Verify database password is correct

### Tables Not Created
- Check Render logs for errors
- Verify `DATABASE_URL` is correct
- The app creates tables automatically on startup

### Performance Issues
- Enable connection pooling in Supabase (Settings → Database → Connection pooling)
- Use the pooling URI instead of direct connection

## Connection Pooling (Optional but Recommended)

For better performance, use Supabase connection pooling:

1. In Supabase, go to Settings → Database
2. Scroll to Connection pooling
3. Enable **Transaction mode**
4. Copy the **Pooling URI**
5. Use this as your `DATABASE_URL` in Render

Pooling URI format:
```
postgresql+asyncpg://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@aws-0-[REGION].pooler.supabase.com:6543/postgres
```
