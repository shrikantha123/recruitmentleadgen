# Deployment Guide for Render with Supabase

This guide will help you deploy the Recruitment Agent application to Render using Supabase as the database.

## Prerequisites

1. **Render Account**: Sign up at [render.com](https://render.com)
2. **Supabase Account**: Sign up at [supabase.com](https://supabase.com)
3. **GitHub Account**: Your code must be on GitHub (already done: https://github.com/shrikantha123/recruitmentleadgen)
4. **API Keys**: Have your Apify and Mindcase API keys ready

## Step 1: Set Up Supabase Database

1. Log in to your Supabase dashboard
2. Click **New Project**
3. Fill in the details:
   - **Name**: `recruitment-agent`
   - **Database Password**: Choose a strong password (save it!)
   - **Region**: Choose the region closest to your users
   - **Pricing Plan**: Free (500MB storage, 2 concurrent connections)
4. Click **Create new project**
5. Wait for the project to be created (takes 1-2 minutes)

### Get Your Database Connection String

1. Go to your Supabase project dashboard
2. Click **Settings** → **Database**
3. Scroll to **Connection String**
4. Copy the **URI** format connection string
5. **Important**: Replace `postgresql://` with `postgresql+asyncpg://` for SQLAlchemy

The connection string format should look like:
```
postgresql+asyncpg://postgres:[YOUR-PASSWORD]@db.[PROJECT-REF].supabase.co:5432/postgres
```

### Enable Database Access

1. In Supabase dashboard, go to **Settings** → **Database**
2. Scroll to **Connection pooling**
3. Enable **Transaction mode** pooling (recommended for production)
4. Copy the **Pooling URI** if you want to use connection pooling:
```
postgresql+asyncpg://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@aws-0-[REGION].pooler.supabase.com:6543/postgres
```

## Step 2: Configure Environment Variables

### Prepare Your Environment Variables
- **DATABASE_URL**: Your Supabase connection string (with `postgresql+asyncpg://` prefix)
- **APIFY_API_TOKEN**: Your Apify API token
- **MINDCASE_API_KEY**: Your Mindcase API key

## Step 3: Deploy the Web Service on Render

### Option A: Using render.yaml (Recommended)

1. Make sure `render.yaml` is in your repository root (already added)
2. In Render dashboard:
   - Click **New** → **Web Service**
   - Connect to your GitHub repository: `shrikantha123/recruitmentleadgen`
   - Render will detect the `render.yaml` file automatically
   - Click **Create Web Service**

3. After creation, add your environment variables:
   - Go to your web service in Render
   - Click **Environment** tab
   - Add the following environment variables:
     - `DATABASE_URL`: Your Supabase connection string (with `postgresql+asyncpg://` prefix)
     - `APIFY_API_TOKEN`: Your Apify API token
     - `MINDCASE_API_KEY`: Your Mindcase API key
   - Click **Save Changes**

### Option B: Manual Configuration

1. In Render dashboard:
   - Click **New** → **Web Service**
   - Connect to your GitHub repository: `shrikantha123/recruitmentleadgen`
   - Configure:
     - **Name**: `recruitment-agent`
     - **Region**: Choose any region (Supabase is global)
     - **Branch**: `master`
     - **Runtime**: `Python 3`
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Click **Advanced** → **Add Environment Variable**:
     - `DATABASE_URL`: Your Supabase connection string (with `postgresql+asyncpg://` prefix)
     - `APIFY_API_TOKEN`: Your Apify API token
     - `MINDCASE_API_KEY`: Your Mindcase API key
   - Click **Create Web Service**

## Step 4: Monitor Deployment

1. Render will automatically build and deploy your application
2. Monitor the build logs in the **Logs** tab
3. Once deployed, you'll get a URL like: `https://recruitment-agent.onrender.com`

## Step 5: Test the Deployment

1. Open your deployment URL
2. Test the health endpoint:
   ```
   https://recruitment-agent.onrender.com/health
   ```
3. Test the root endpoint:
   ```
   https://recruitment-agent.onrender.com/
   ```
4. Access the frontend:
   ```
   https://recruitment-agent.onrender.com/ui
   ```

## Step 6: Database Initialization

The application will automatically create tables on startup. However, if you need to verify:

### Using Supabase SQL Editor

1. Go to your Supabase project dashboard
2. Click **SQL Editor** → **New query**
3. Run this query to verify tables:
```sql
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public'
ORDER BY table_name;
```

### Using Table Editor

1. Go to your Supabase project dashboard
2. Click **Table Editor**
3. You should see all tables created automatically:
   - companies
   - enriched_leads
   - final_leads
   - linkedin_jobs
   - mindcase_companies
   - mindcase_founders
   - naukri_jobs
   - pipeline_runs
   - stage_runs

## Important Notes

### Free Tier Limitations
- **Render Free tier**: Web services spin down after 15 minutes of inactivity
- **Render Cold starts**: Can take 30-60 seconds
- **Supabase Free tier**: 500MB database storage, 2 concurrent connections
- **Supabase Limits**: 50MB file storage, 1GB bandwidth per month

### Environment Variables Security
- Never commit `.env` file to GitHub (already in `.gitignore`)
- Always use Render's environment variables for sensitive data
- Rotate your API keys if they're ever compromised

### Database Connection
- The app uses `asyncpg` driver for async PostgreSQL operations
- Make sure your `DATABASE_URL` uses `postgresql+asyncpg://` prefix
- **Supabase Connection Pooling**: Enable transaction mode pooling for better performance
- The database connection pool is automatically managed by SQLAlchemy
- Supabase provides automatic backups and point-in-time recovery

### Scaling
- For production, consider upgrading to paid plans
- Add horizontal scaling for web services
- Use read replicas for database if needed

## Troubleshooting

### Build Fails
- Check the build logs for specific errors
- Ensure all dependencies are in `requirements.txt`
- Verify Python version compatibility

### Database Connection Error
- Verify `DATABASE_URL` format is correct (use `postgresql+asyncpg://` prefix)
- Check if Supabase project is active (not paused)
- Verify your database password is correct
- Ensure Supabase project is not suspended due to limits
- Check Supabase status page: https://status.supabase.com

### 502 Bad Gateway
- Service might be spinning up (wait 1-2 minutes)
- Check if the service crashed (view logs)
- Verify the start command is correct

### Application Not Responding
- Check the logs for runtime errors
- Verify environment variables are set correctly
- Ensure API keys are valid

## Post-Deployment Checklist

- [ ] Database tables created successfully
- [ ] Health endpoint returns 200 OK
- [ ] Frontend loads at `/ui`
- [ ] API endpoints are accessible
- [ ] Environment variables are set
- [ ] Logs show no critical errors
- [ ] Test a real scrape operation

## Cost Optimization

1. **Supabase Database**: Free tier includes 500MB storage (sufficient for most use cases)
   - Pro plan starts at $25/month for 8GB storage
2. **Render Web Service**: Free tier is sufficient for development/testing
   - Standard plan starts at $7/month for better performance
3. **Monitoring**: Set up alerts for downtime or errors
4. **Backups**: Supabase provides automatic daily backups on free tier
5. **Connection Pooling**: Use Supabase connection pooling to reduce connection costs

## Next Steps

1. Set up a custom domain (optional)
2. Configure SSL certificates (automatic on Render)
3. Set up monitoring and alerting
4. Implement CI/CD pipeline
5. Add automated testing before deployment

## Supabase Benefits

### Why Supabase?
- **Free Tier**: 500MB database storage, 2 concurrent connections
- **Built-in Features**: Authentication, storage, real-time subscriptions
- **PostgreSQL**: Full PostgreSQL database with extensions
- **Dashboard**: Easy-to-use web interface for database management
- **Backups**: Automatic daily backups, point-in-time recovery
- **API**: Auto-generated REST and GraphQL APIs
- **Security**: Row-level security, built-in authentication

### Supabase Dashboard Features
- **Table Editor**: Visual database management
- **SQL Editor**: Run SQL queries directly
- **Database Logs**: View query logs and performance
- **API Docs**: Auto-generated API documentation
- **Authentication**: Built-in user management
- **Storage**: File storage for attachments

## Support

If you encounter issues:
- Check Render's documentation: https://render.com/docs
- View Render status page: https://status.render.com
- Check your service logs in Render dashboard
