# Deployment Guide for Render

This guide will help you deploy the Recruitment Agent application to Render.

## Prerequisites

1. **Render Account**: Sign up at [render.com](https://render.com)
2. **GitHub Account**: Your code must be on GitHub (already done: https://github.com/shrikantha123/recruitmentleadgen)
3. **API Keys**: Have your Apify and Mindcase API keys ready

## Step 1: Set Up PostgreSQL Database on Render

1. Log in to your Render dashboard
2. Click **New** → **PostgreSQL**
3. Fill in the details:
   - **Name**: `recruitment-db`
   - **Database Name**: `leadgen`
   - **User**: `postgres`
   - **Region**: Choose the region closest to your users
   - **Plan**: Select **Free** or paid plan based on your needs
4. Click **Create Database**
5. Wait for the database to be created (takes 2-3 minutes)
6. Copy the **Internal Database URL** from the database page (you'll need this later)

## Step 2: Configure Environment Variables

After creating the database, you need to set up environment variables for your web service.

### Get Your Database URL
1. Go to your PostgreSQL database in Render
2. Copy the **Internal Database URL** (format: `postgresql://postgres:password@host:port/leadgen`)
3. **Important**: Replace `postgresql://` with `postgresql+asyncpg://` for SQLAlchemy

### Prepare Your API Keys
- **APIFY_API_TOKEN**: Your Apify API token
- **MINDCASE_API_KEY**: Your Mindcase API key

## Step 3: Deploy the Web Service

### Option A: Using render.yaml (Recommended)

1. Make sure `render.yaml` is in your repository root
2. Push the `render.yaml` file to GitHub:
   ```bash
   git add render.yaml
   git commit -m "Add Render deployment configuration"
   git push origin master
   ```

3. In Render dashboard:
   - Click **New** → **Web Service**
   - Connect to your GitHub repository: `shrikantha123/recruitmentleadgen`
   - Render will detect the `render.yaml` file automatically
   - Click **Create Web Service**

4. After creation, add your environment variables:
   - Go to your web service in Render
   - Click **Environment** tab
   - Add the following environment variables:
     - `APIFY_API_TOKEN`: Your Apify API token
     - `MINDCASE_API_KEY`: Your Mindcase API key
   - The `DATABASE_URL` will be automatically configured from render.yaml

### Option B: Manual Configuration

1. In Render dashboard:
   - Click **New** → **Web Service**
   - Connect to your GitHub repository: `shrikantha123/recruitmentleadgen`
   - Configure:
     - **Name**: `recruitment-agent`
     - **Region**: Same as your database
     - **Branch**: `master`
     - **Runtime**: `Python 3`
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Click **Advanced** → **Add Environment Variable**:
     - `DATABASE_URL`: Your PostgreSQL connection string (with `postgresql+asyncpg://`)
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

1. Go to your PostgreSQL database in Render
2. Click **Connect** → **External Connection**
3. Use a PostgreSQL client to connect and verify tables were created

## Important Notes

### Free Tier Limitations
- Render Free tier services spin down after 15 minutes of inactivity
- Cold starts can take 30-60 seconds
- Database free tier has 90MB storage limit

### Environment Variables Security
- Never commit `.env` file to GitHub (already in `.gitignore`)
- Always use Render's environment variables for sensitive data
- Rotate your API keys if they're ever compromised

### Database Connection
- The app uses `asyncpg` driver for async PostgreSQL operations
- Make sure your `DATABASE_URL` uses `postgresql+asyncpg://` prefix
- The database connection pool is automatically managed by SQLAlchemy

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
- Verify `DATABASE_URL` format is correct
- Check if database is in the same region as web service
- Ensure database is not in a suspended state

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

1. **Database**: Consider using a paid plan for production (starts at $7/month)
2. **Web Service**: Free tier is sufficient for development/testing
3. **Monitoring**: Set up alerts for downtime or errors
4. **Backups**: Enable automated database backups (paid plans only)

## Next Steps

1. Set up a custom domain (optional)
2. Configure SSL certificates (automatic on Render)
3. Set up monitoring and alerting
4. Implement CI/CD pipeline
5. Add automated testing before deployment

## Support

If you encounter issues:
- Check Render's documentation: https://render.com/docs
- View Render status page: https://status.render.com
- Check your service logs in Render dashboard
