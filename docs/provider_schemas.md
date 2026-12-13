# Provider Schema Research

This document contains the actual input and output schemas for all external providers used in the recruitment agency lead generation system.

## Table of Contents
1. [Apify - Leads Finder](#apify---leads-finder)
2. [Apify - Naukri Jobs Feed](#apify---naukri-jobs-feed)
3. [Apify - LinkedIn Job Scraper](#apify---linkedin-job-scraper)
4. [Mindcase - Professional Email Lookup](#mindcase---professional-email-lookup)
5. [Mindcase - India Funding Companies](#mindcase---india-funding-companies)
6. [Mindcase - India Funding Founders](#mindcase---india-funding-founders)

---

## Apify - Leads Finder

**Actor ID:** `code_crafter/leads-finder`  
**Purpose:** Generate targeted B2B contact lists with verified emails, LinkedIn profiles, and company data  
**Pricing:** $1.50 per 1,000 leads (free plan capped at 100 leads/run)  
**Documentation:** https://apify.com/code_crafter/leads-finder

### Authentication
- Apify API Token (Bearer token)
- Base URL: `https://api.apify.com/v2`

### Input Schema

All fields are optional. Arrays are accepted for most filter fields.

#### General Fields
- `fetch_count` (integer, default: 100000) - Max leads to fetch. Leave empty to fetch all matches.
- `file_name` (string) - Custom run label / export name.

#### People Targeting
- `contact_job_title` (array) - Include these job titles (e.g., "realtor", "software developer", "teacher")
- `contact_not_job_title` (array) - Exclude these job titles
- `seniority_level` (array) - Founder, Owner, C-Level, Director, VP, Head, Manager, Senior, Entry, Trainee
- `functional_level` (array) - C-Level, Finance, Product, Engineering, Design, HR, IT, Legal, Marketing, Operations, Sales, Support

#### Location (Include)
- `contact_location` (array) - Region/Country/State (e.g., "EMEA", "United States", "California, US")
- `contact_city` (array) - One or more cities (use instead of Location for city-level targeting only)

#### Location (Exclude)
- `contact_not_location` (array) - Region/Country/State to exclude
- `contact_not_city` (array) - One or more cities to exclude

#### Email Quality
- `email_status` (array, default: ["validated"]) - `validated`, `not_validated`, `unknown`

#### Company Targeting
- `company_domain` (array) - Limit to specific domains (e.g., "google.com", "https://apple.com")
- `size` (array) - 0–1, 2–10, 11–20, 21–50, 51–100, 101–200, 201–500, 501–1000, 1001–2000, 2001–5000, 10000+
- `company_industry` (array) - Include industries
- `company_not_industry` (array) - Exclude industries
- `company_keywords` (array) - Include free-text keywords
- `company_not_keywords` (array) - Exclude free-text keywords
- `min_revenue` (string) - Minimum revenue (bands: 100K → 10B)
- `max_revenue` (string) - Maximum revenue
- `funding` (array) - Seed, Angel, Series A…F, Venture, Debt, Convertible, PE, Other

### Output Schema

Results are returned as an array of objects with the following fields:

#### Person Fields
- `first_name` (string)
- `last_name` (string)
- `full_name` (string)
- `job_title` (string)
- `headline` (string)
- `functional_level` (string)
- `seniority_level` (string)
- `email` (string) - Verified when available
- `mobile_number` (string) - Available for paying Apify plan users only
- `personal_email` (string)
- `linkedin` (string) - Profile link
- `city` (string)
- `state` (string)
- `country` (string)

#### Company Fields
- `company_name` (string)
- `company_domain` (string)
- `company_website` (string) - Link
- `company_linkedin` (string) - Link
- `company_linkedin_uid` (string)
- `company_size` (string)
- `industry` (string)
- `company_description` (string)
- `company_annual_revenue` (string)
- `company_annual_revenue_clean` (string)
- `company_total_funding` (string)
- `company_total_funding_clean` (string)
- `company_founded_year` (integer)
- `company_phone` (string)
- `company_street_address` (string)
- `company_city` (string)
- `company_state` (string)
- `company_country` (string)
- `company_postal_code` (string)
- `company_full_address` (string)
- `company_market_cap` (string) - If public

#### Context Fields
- `keywords` (array)
- `company_technologies` (array)

### Representative Input Example
```json
{
  "contact_job_title": ["Founder", "Co-Founder", "CEO"],
  "seniority_level": ["Founder", "C-Level"],
  "contact_location": ["India"],
  "company_domain": ["example.com"],
  "email_status": ["validated"],
  "fetch_count": 100
}
```

### Representative Output Example
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "full_name": "John Doe",
  "job_title": "Founder",
  "headline": "Building the future",
  "functional_level": "C-Level",
  "seniority_level": "Founder",
  "email": "john@example.com",
  "linkedin": "https://www.linkedin.com/in/johndoe",
  "city": "Bangalore",
  "state": "Karnataka",
  "country": "India",
  "company_name": "Example Corp",
  "company_domain": "example.com",
  "company_website": "https://example.com",
  "company_linkedin": "https://www.linkedin.com/company/examplecorp",
  "company_size": "11-50",
  "industry": "Technology",
  "company_description": "A technology company",
  "company_total_funding": "5000000"
}
```

### Pagination and Limits
- Results are returned in the actor's dataset
- No explicit pagination in input - use `fetch_count` to limit results
- Free plan: 100 leads/run maximum
- Mobile numbers only available on paid Apify plans

### Limitations
- Mobile numbers are only enriched for paying Apify plan users
- Free plan caps at 100 leads per run
- Email verification status may not be 100% accurate
- Company data completeness varies by source

---

## Apify - Naukri Jobs Feed

**Actor ID:** `blackfalcondata/naukri-jobs-feed`  
**Purpose:** Extract structured job data from naukri.com (India's largest job board)  
**Pricing:** $0.27 per 1,000 results (paid plans), $0.39 per 1,000 (free plan)  
**Documentation:** https://apify.com/blackfalcondata/naukri-jobs-feed

### Authentication
- Apify API Token (Bearer token)
- Base URL: `https://api.apify.com/v2`

### Input Schema

#### Primary Search Parameters
- `keyword` (string) - Canonical job search keyword (e.g., 'python developer', 'data analyst'). Not required if jobIds, startUrls, companyGroupIds, or searchQueries is provided. Alias: `query`
- `searchQueries` (array) - Run one search task per entry. Mutually exclusive with `keyword`.
- `location` (string) - Filter by location (e.g., 'Bangalore', 'Mumbai', 'Delhi')
- `maxResults` (integer) - Maximum number of jobs to return (0 = unlimited). Aliases: `limit`, `maxItems`

#### Job Identification
- `jobIds` (array) - Fetch specific jobs by their Naukri job IDs (skips keyword search)
- `startUrls` (array) - Paste any naukri.com URL (single-job pages, search-results, SEO URLs)
- `ignoreUrlFailures` (boolean, default: true) - When true, unparseable startUrls are logged and skipped

#### Filters
- `skills` (array) - Only include jobs matching these skill names (e.g., ['Python', 'Django', 'AWS'])
- `experience` (string) - Experience filter shortcut. Accepts ranges like "0-1", "3-6", "10-15", "5+", or labels: fresher, entry, junior, mid, senior, lead
- `experienceMin` (integer) - Minimum years of experience
- `experienceMax` (integer) - Maximum years of experience
- `salary` (string) - Salary range filter in lakhs per annum
- `workMode` (string) - Work mode filter (e.g., "office", "remote", "hybrid")
- `datePosted` (string) - Posted date filter in days (e.g., "7" for last 7 days)
- `sortBy` (string) - Sort results by relevance or posting date

#### Posting Type Filter
- `postedBy` (string) - "Company" for direct employer postings, "Consultant" for consultants, "Both" (default) for everything

#### Output Modes
- `compact` (boolean, default: false) - Compact mode returns only core fields for AI/MCP workflows
- `fetchDetails` (boolean, default: false) - Enable detail enrichment (full descriptions, company metadata)
- `incremental` (boolean, default: false) - Enable incremental mode for recurring runs
- `stateKey` (string) - State key for incremental mode tracking
- `emitUnchanged` (boolean, default: false) - Include unchanged records in incremental mode
- `emitExpired` (boolean, default: false) - Include expired records in incremental mode
- `skipReposts` (boolean, default: false) - Skip detected reposts in incremental mode

#### Additional Features
- `ambitionBox` (boolean, default: false) - Include AmbitionBox enrichment data
- `descriptionMaxLength` (integer) - Limit description length
- `descriptionFormat` (string) - Description format: "text", "html", "markdown", or "all"
- `excludeEmptyFields` (boolean, default: false) - Exclude empty fields from output

### Output Schema

#### Core Fields (always present in standard mode)
- `jobId` (string) - Unique Naukri job ID
- `title` (string) - Job title
- `companyName` (string) - Company name
- `companyId` (integer) - Company ID
- `experienceText` (string) - Experience range as text (e.g., "0-1 Yrs")
- `minimumExperience` (integer) - Minimum years of experience
- `maximumExperience` (integer) - Maximum years of experience
- `salary` (string) - Salary text (e.g., "Not disclosed", "5-10 Lakhs")
- `salaryMin` (integer) - Minimum salary in numeric form
- `salaryMax` (integer) - Maximum salary in numeric form
- `location` (string) - Job location
- `skills` (array) - Array of skill tags
- `createdDate` (string) - ISO timestamp when job was created
- `portalUrl` (string) - URL to the job on Naukri
- `logoPath` (string) - Company logo URL
- `industry` (string) - Industry classification
- `viewCount` (integer) - Number of views

#### Detail Fields (when `fetchDetails: true`)
- `description` (string) - Plain text job description
- `descriptionHtml` (string) - Raw HTML job description
- `descriptionMarkdown` (string) - Markdown job description
- `roleCategory` (string) - Role category
- `functionalArea` (string) - Functional area
- `jobRole` (string) - Specific job role
- `employmentType` (string) - Employment type (e.g., "Full Time, Permanent")
- `educationUG` (array) - Undergraduate education requirements
- `educationPG` (array) - Postgraduate education requirements
- `applyCount` (integer) - Number of applicants
- `vacancy` (integer) - Number of vacancies
- `wfhType` (string) - Work from home type (e.g., "office", "remote", "hybrid")
- `companyDescription` (string) - Company description
- `scrapedAt` (string) - ISO timestamp when scraped
- `searchKeyword` (string) - Keyword that matched this job

#### AmbitionBox Fields (when `ambitionBox: true`)
- `ambitionBox.url` (string) - AmbitionBox URL
- `ambitionBox.rating` (string) - Company rating
- `ambitionBox.reviewsCount` (integer) - Number of reviews

#### Walk-in Interview Fields (when applicable)
- `walkinJob` (boolean) - Whether this is a walk-in job
- `walkInDetail` (object) - Structured walk-in details including:
  - HR contact name
  - HR phone number
  - Venue address
  - Walk-in dates
  - Daily timing
  - Saturday/Sunday working flags
  - Google Maps URL

#### Incremental Mode Fields (when `incremental: true`)
- `changeType` (string) - One of: `NEW`, `UPDATED`, `UNCHANGED`, `REAPPEARED`, `EXPIRED`
- `isRepost` (boolean) - Whether this is a detected repost
- `repostOfId` (string) - Job ID this is a repost of
- `repostDetectedAt` (string) - When repost was detected

#### Compact Mode Fields (when `compact: true`)
Only core fields: `jobId`, `title`, `companyName`, `location`, `salary`, `experienceText`, `skills`, `createdDate`, `walkinJob`, `consultant`

### Representative Input Example
```json
{
  "keyword": "python developer",
  "location": "Bangalore",
  "maxResults": 100,
  "fetchDetails": true,
  "postedBy": "Company",
  "datePosted": "7"
}
```

### Representative Output Example
```json
{
  "jobId": "100426916818",
  "title": "Custom Software Engineer",
  "companyName": "Accenture",
  "companyId": 27117,
  "experienceText": "0-1 Yrs",
  "minimumExperience": 0,
  "maximumExperience": 1,
  "salary": "Not disclosed",
  "location": "Chennai",
  "skills": ["software engineer", "kubernetes", "rest", "restful"],
  "createdDate": "2026-04-10T10:28:15.508Z",
  "portalUrl": "https://www.naukri.com/job-listings-custom-software-engineer-accenture-solutions-pvt-ltd-chennai-0-to-1-years-100426916818",
  "logoPath": "https://img.naukimg.com/logo_images/groups/v1/10476.gif",
  "industry": "IT Services & Consulting",
  "viewCount": 2369,
  "description": "Project Role : Custom Software Engineer...",
  "descriptionHtml": "<b>Project Role :</b>Custom Software Engineer...",
  "descriptionMarkdown": "**Project Role :**Custom Software Engineer...",
  "roleCategory": "Software Development",
  "functionalArea": "Engineering - Software & QA",
  "jobRole": "Search Engineer",
  "employmentType": "Full Time, Permanent",
  "applyCount": 719,
  "wfhType": "office",
  "companyDescription": "About Accenture...",
  "scrapedAt": "2026-04-12T21:33:15.812Z",
  "searchKeyword": "software engineer"
}
```

### Pagination and Limits
- Results returned in actor's dataset
- Use `maxResults` to limit total results
- Run stops after 12 hours if no timeout set
- Run stops if no new results for 60 minutes
- Incremental mode: First run builds baseline, subsequent runs charge only for changes

### Limitations
- Salary filter is not strictly enforced by Naukri's API (many jobs hide salary)
- Data completeness varies by job posting
- Some fields may be null if not provided by source
- Consultant vs Company classification may not be 100% accurate

---

## Apify - LinkedIn Job Scraper

**Actor ID:** `worldunboxer/rapid-linkedin-scraper`  
**Purpose:** Scrape LinkedIn job postings with advanced search and filtering  
**Pricing:** $0.10 per 1,000 job results  
**Documentation:** https://apify.com/worldunboxer/rapid-linkedin-scraper

### Authentication
- Apify API Token (Bearer token)
- Base URL: `https://api.apify.com/v2`

### Input Schema

#### Primary Search Parameters
- `jobs_titles` (array of strings) - Job titles or keywords to search. Each is searched separately and results merged.
- `location` (string) - Broad location such as "Worldwide", "Europe", "Canada", or full string like "San Francisco, CA"
- `cities` (array of strings) - Specific cities (each searched separately). Add state/country for disambiguation.

#### Search Filters
- `distance` (integer) - Radius in miles around Location, Cities, or Location IDs. Empty uses LinkedIn's default (25 miles)
- `company_names` (array of strings) - Only jobs from these companies (named as on LinkedIn)
- `posted_within` (select) - "Any Time", "Past 24 hours", "Past Week", "Past Month"
- `easy_apply` (boolean, default: false) - Only jobs with LinkedIn's "Easy Apply"
- `early_applicant_only` (boolean, default: false) - Only jobs marked "Be an early applicant" (Under 10 applicants)

#### Enrichment Options
- `include_job_details` (boolean, default: false) - Opens each job's page to add job enrichment fields (billed separately)
- `include_full_company_details` (boolean, default: false) - Opens company LinkedIn page for company enrichment (billed separately)
- `include_contact_details` (boolean, default: false) - Extract contact emails from description

#### Scraper Mode
- `scrape_mode` (string, default: "detailed") - Controls data collection:
  - `quick` - Basic job listing fields only
  - `detailed` (default) - Everything in Quick plus job page data
  - `full` - Everything in Detailed plus company page data

#### Duplicate Prevention
- `skip_duplicate_jobs` (boolean, default: true) - Skip jobs already collected
- `job_ids_seen` (array of strings) - Previously collected job IDs to skip

#### Result Limits
- `jobs_entries` (integer, default: 1000) - Maximum number of job entries to return

### Output Schema

#### Job Listing Fields (always present)
- `job_id` (string) - Unique LinkedIn job identifier
- `job_url` (string) - Direct link to the job on LinkedIn
- `search_keyword` (string) - The title that found the job (not returned when no titles given)
- `job_title` (string) - Title of the position
- `company_name` (string) - Hiring company
- `company_url` (string) - Company's LinkedIn page
- `company_logo_url` (string) - Company logo image URL
- `location` (string) - Where the job is located
- `time_posted` (string) - Relative posting time (e.g., "2 days ago")
- `posted_date` (string) - Posting date (ISO, date only, e.g., "2026-09-24")
- `hiring_badge` (string) - LinkedIn's badge (e.g., "Actively Hiring", "Be an early applicant")
- `is_actively_hiring` (boolean) - True with "Actively Hiring" badge
- `is_early_applicant` (boolean) - True with "Be an early applicant" badge

#### Job Enrichment Fields (when `include_job_details: true`)
- `company_id` (string) - Numeric LinkedIn company ID
- `num_applicants` (string) - Applicants so far
- `salary_range` (string) - Compensation when published
- `job_description` (string) - Full description as plain text
- `job_description_raw_html` (string) - Full description as raw HTML
- `seniority_level` (string) - Seniority level LinkedIn lists
- `employment_type` (string) - Full-time, part-time, contract, etc.
- `industries` (string) - Industries related to the job
- `easy_apply` (boolean) - Whether LinkedIn Easy Apply is available
- `job_poster_name` (string) - Name of person who posted the job
- `job_poster_headline` (string) - Poster's LinkedIn headline
- `job_poster_profile_url` (string) - Link to poster's LinkedIn profile
- `job_poster_photo_url` (string) - Poster's profile photo URL
- `contact_email` (string) - Valid email found in description (only when `include_contact_details: true`)

#### Company Enrichment Fields (when `include_full_company_details: true`)
- `company_details_status` (string) - "ok", "failed", or "no_company_page"
- `company_page_type` (string) - "company", "showcase", or "school"
- `company_followers` (integer) - Followers of the page
- `company_industry` (string) - Industry the page shows
- `company_tagline` (string) - Tagline under the name
- `company_description` (string) - Page's About text
- `company_website` (string) - Company's website
- `company_size` (string) - Size bracket (e.g., "51-200 employees")
- `company_size_min` (integer) - Lower number of size bracket
- `company_size_max` (integer) - Upper number of size bracket
- `company_employees_on_linkedin` (integer) - LinkedIn members listing this company as employer
- `company_organization_type` (string) - "Privately Held", "Public Company", "Nonprofit", etc.
- `company_headquarters` (string) - Headquarters location
- `company_founded_year` (integer) - Year company was founded
- `company_specialities` (string) - Company specialities

### Representative Input Example
```json
{
  "jobs_titles": ["Software Engineer", "Data Scientist"],
  "location": "India",
  "posted_within": "Past Week",
  "include_job_details": true,
  "include_full_company_details": false,
  "jobs_entries": 100
}
```

### Representative Output Example
```json
{
  "job_id": "1234567890",
  "job_url": "https://www.linkedin.com/jobs/view/1234567890",
  "search_keyword": "Software Engineer",
  "job_title": "Senior Software Engineer",
  "company_name": "Tech Corp",
  "company_url": "https://www.linkedin.com/company/tech-corp",
  "company_logo_url": "https://media.licdn.com/dms/image/...",
  "location": "Bangalore, Karnataka, India",
  "time_posted": "2 days ago",
  "posted_date": "2026-09-24",
  "hiring_badge": "Actively Hiring",
  "is_actively_hiring": true,
  "is_early_applicant": false,
  "company_id": "1234567",
  "num_applicants": "45",
  "salary_range": "$120,000/yr - $160,000/yr",
  "job_description": "We are looking for an experienced Software Engineer...",
  "seniority_level": "Mid-Senior level",
  "employment_type": "Full-time",
  "industries": "Information Technology",
  "easy_apply": true,
  "job_poster_name": "Alex Morgan",
  "job_poster_headline": "Talent Partner at Tech Corp",
  "job_poster_profile_url": "https://www.linkedin.com/in/alex-morgan-example"
}
```

### Pagination and Limits
- Results returned in actor's dataset
- Use `jobs_entries` to limit total results
- Duplicate prevention via `job_ids_seen` and `skip_duplicate_jobs`
- Only new jobs are returned when using duplicate prevention; skipped jobs are not charged

### Limitations
- Company enrichment fields depend on LinkedIn page availability
- Some jobs may not have company pages
- Salary information is not always available
- Applicant counts may not be real-time
- LinkedIn may rate limit or block aggressive scraping

---

## Mindcase - Professional Email Lookup

**API Endpoint:** `/v1/data/people/professional-email/run`  
**Purpose:** Find a person's current professional email from LinkedIn URL or name and company  
**Pricing:** $0.04 per email (LinkedIn URL), $0.05 per email (name + company)  
**Documentation:** https://docs.mindcase.co/apis/people/professional-email

### Authentication
- Bearer API Token in Authorization header
- Base URL: `https://api.mindcase.co`
- Key format: `mk_live_xxxxxxxxxxxxxxxxxxxx`
- Get key at: https://console.mindcase.co

### Input Schema

Send inputs under `params` in the request body.

#### By LinkedIn URL
- `linkedinUrls` (array of strings) - LinkedIn profile URLs of people to find professional emails for
  - Format: `https://www.linkedin.com/in/username`
  - Each URL is one lookup

#### By Name and Company
- `people` (array of strings) - One person per line: full name, comma (or tab), then company domain or name
  - Format: "Paul D'Ambra, posthog.com" or "Satya Nadella, Microsoft"
  - A domain is used as given; a company name is turned into the domain the company sends email from
  - Each entry is one lookup

**Note:** Only one of `linkedinUrls` or `people` should be provided per request.

### Output Schema

Each result row contains:

- `Input` (string) - The input you sent (LinkedIn URL or "Name, Company")
- `Profile URL` (string) - LinkedIn profile URL (empty when searching by name+company)
- `Full Name` (string) - Person's full name
- `Company` (string) - Company name
- `Domain` (string) - Company domain the email belongs to
- `Email` (string) - Professional email address
- `Email Status` (string) - Email verification status (e.g., "deliverable")
- `Catch-All Domain` (boolean) - Whether the domain is a catch-all (accepts any address)

### Representative Input Example (LinkedIn URLs)
```json
{
  "params": {
    "linkedinUrls": [
      "https://www.linkedin.com/in/satyanadella",
      "https://www.linkedin.com/in/sundarpichai"
    ]
  }
}
```

### Representative Input Example (Name + Company)
```json
{
  "params": {
    "people": [
      "Jensen Huang, nvidia.com",
      "Arvind Krishna, ibm.com"
    ]
  }
}
```

### Representative Output Example
```json
{
  "data": [
    {
      "Input": "https://www.linkedin.com/in/satyanadella",
      "Profile URL": "https://www.linkedin.com/in/satyanadella",
      "Full Name": "Satya Nadella",
      "Company": "microsoft.com",
      "Domain": "microsoft.com",
      "Email": "snadella@microsoft.com",
      "Email Status": "deliverable",
      "Catch-All Domain": false
    },
    {
      "Input": "Jensen Huang, nvidia.com",
      "Profile URL": "",
      "Full Name": "Jensen Huang",
      "Company": "nvidia.com",
      "Domain": "nvidia.com",
      "Email": "jhuang@nvidia.com",
      "Email Status": "deliverable",
      "Catch-All Domain": false
    }
  ]
}
```

### Pagination and Result Retrieval
- Add `?wait=true` to the URL to get results in the same response
- Without `wait=true`, you get a job ID and must poll for completion
- Large runs can be paged or downloaded as CSV, JSON, or Excel
- Pay per row delivered (failed runs cost nothing)

### Limitations
- Only addresses verified as deliverable are returned
- People who changed jobs come back at their new employer, not the old one
- Not all professionals have discoverable professional emails
- Company name to domain resolution may not always be accurate
- Catch-all domains (that accept any address) are flagged but not excluded

---

## Mindcase - India Funding Companies

**API Endpoint:** `/v1/data/india-funding/companies/run`  
**Purpose:** Every Indian startup that raised venture funding, with status, total raised, investors, and founders  
**Pricing:** FREE ($0 per company)  
**Documentation:** https://mindcase.co/api/india-funding/companies

### Authentication
- Bearer API Token in Authorization header
- Base URL: `https://api.mindcase.co`
- Key format: `mk_live_xxxxxxxxxxxxxxxxxxxx`

### Input Schema

Send inputs under `params` in the request body. All fields are optional.

#### Identification Filters
- `companyIds` (array of strings) - Specific company IDs to fetch
- `nameOrWebsite` (string) - Company name or website to search for

#### Status Filter
- `status` (string) - Company status: "live", "acquired", "shut_down", "listed"

#### Sector and Location Filters
- `sector` (string) - Industry sector
- `hqCountry` (string) - Headquarters country

#### Investor Filter
- `investor` (string) - Investor name to filter by

#### Funding Filters
- `minTotalRaised` (number) - Minimum total raised in USD
- `lastRoundFrom` (string) - Last round stage filter (e.g., "Series A")
- `lastRoundTo` (string) - Last round stage filter upper bound

#### Output Limits
- `maxResults` (integer) - Maximum number of results to return

### Output Schema

Each result row contains:

#### Company Identification
- `Company ID` (string) - Unique company identifier
- `Company` (string) - Company name
- `Website` (string) - Company website URL
- `Company LinkedIn` (string) - LinkedIn page URL

#### Status Information
- `Status` (string) - "live", "acquired", "shut_down", "listed"
- `Acquirer` (string) - Company that acquired this (if acquired)
- `Exit Year` (integer) - Year of exit (if applicable)
- `Status Note` (string) - Additional status information

#### Company Details
- `HQ Country` (string) - Headquarters country
- `Sector` (string) - Primary industry sector
- `Sub-sector` (string) - Sub-sector classification
- `Founded Year` (integer) - Year company was founded
- `Description` (string) - Company description

#### Funding Information
- `Rounds` (integer) - Number of funding rounds
- `Total Raised (USD)` (number) - Total funding raised in USD
- `First Round Month` (string) - Month of first funding round (YYYY-MM)
- `Last Round Month` (string) - Month of last funding round (YYYY-MM)
- `Last Round Stage` (string) - Stage of last funding round (e.g., "Series B")
- `Last Round (USD)` (number) - Amount of last funding round in USD

#### Investor Information
- `Lead Investors` (array) - Array of lead investor names
- `All Investors` (array) - Array of all investor names

#### Founder Information
- `Founders` (array) - Array of founder names
- `Founder LinkedIns` (array) - Array of founder LinkedIn profile URLs

### Representative Input Example
```json
{
  "params": {
    "status": "live",
    "sector": "Fintech",
    "minTotalRaised": 1000000,
    "maxResults": 50
  }
}
```

### Representative Output Example
```json
{
  "data": [
    {
      "Company ID": "pronto",
      "Company": "Pronto",
      "Status": "acquired",
      "Acquirer": "Provision Labs",
      "Exit Year": 2026,
      "Status Note": "Pronto was acquired by Provision Labs in 2026.",
      "HQ Country": "India",
      "Sector": "Consumer Services",
      "Sub-sector": "Hyperlocal Services",
      "Founded Year": 2024,
      "Website": "withpronto.com",
      "Company LinkedIn": "www.linkedin.com/company/withpronto",
      "Description": "Founded in 2024, Pronto operates in Consumer Services...",
      "Rounds": 3,
      "Total Raised (USD)": 38000000,
      "First Round Month": "2025-05",
      "Last Round Month": "2026-03",
      "Last Round Stage": "Series B",
      "Last Round (USD)": 25000000,
      "Lead Investors": ["Investor A", "Investor B"],
      "All Investors": ["Investor A", "Investor B", "Investor C", "Investor D"],
      "Founders": ["Founder Name"],
      "Founder LinkedIns": ["https://www.linkedin.com/in/founder"]
    }
  ]
}
```

### Pagination and Result Retrieval
- Add `?wait=true` to get results in the same response
- Without `wait=true`, you get a job ID and must poll for completion
- Large runs can be paged or downloaded as CSV, JSON, or Excel
- Free API - no charge for results

### Limitations
- Data is limited to Indian startups that raised venture funding
- Not all companies may have complete founder information
- Some fields may be null if not available
- Real-time updates depend on Mindcase's data refresh schedule

---

## Mindcase - India Funding Founders

**API Endpoint:** `/v1/data/india-funding/founders/run`  
**Purpose:** Founders of every venture-funded Indian startup, with verified LinkedIn, current status, and where they work now  
**Pricing:** FREE ($0 per founder)  
**Documentation:** https://mindcase.co/api/india-funding/founders

### Authentication
- Bearer API Token in Authorization header
- Base URL: `https://api.mindcase.co`
- Key format: `mk_live_xxxxxxxxxxxxxxxxxxxx`

### Input Schema

Send inputs under `params` in the request body. All fields are optional.

#### Identification Filters
- `companyIds` (array of strings) - Specific company IDs to fetch founders for
- `founderName` (string) - Founder name to search for

#### Status Filters
- `stillAtCompany` (string) - Filter by whether still at company: "true", "false", or "all"
- `nowCompany` (string) - Current company name to filter by

#### Output Limits
- `maxResults` (integer) - Maximum number of results to return

### Output Schema

Each result row contains:

#### Founder Identification
- `Founder ID` (string) - Unique founder identifier
- `Company ID` (string) - Company ID
- `Company` (string) - Company name
- `Founder` (string) - Founder name
- `LinkedIn URL` (string) - Founder's LinkedIn profile URL

#### Role Information
- `Title at Company` (string) - Role/title at the company (e.g., "Co-Founder", "CEO")
- `Started at Company` (string) - Month/year when started at company (YYYY-MM)
- `Left Company` (string) - Month/year when left company (YYYY-MM), or null if still there
- `Still at Company` (boolean) - Whether still at the company

#### Current Information
- `Now Title` (string) - Current job title (if left)
- `Now Company` (string) - Current company (if left)
- `LinkedIn Followers` (integer) - Number of LinkedIn followers

#### Background
- `Education` (string) - Educational background
- `Headline` (string) - LinkedIn headline

### Representative Input Example
```json
{
  "params": {
    "companyIds": ["pronto", "recove"],
    "stillAtCompany": "true",
    "maxResults": 20
  }
}
```

### Representative Output Example
```json
{
  "data": [
    {
      "Founder ID": "reco--nirja-bhatt",
      "Company ID": "reco",
      "Company": "Recove",
      "Founder": "Nirja Bhatt",
      "LinkedIn URL": "https://www.linkedin.com/in/nirja-bhatt",
      "Title at Company": "Co-Founder",
      "Started at Company": "Jul-2024",
      "Left Company": "Sep-2025",
      "Still at Company": false,
      "Now Title": "Founder",
      "Now Company": "Laani",
      "LinkedIn Followers": 3223,
      "Education": "Harvard Business School (Master of Business Administration - MBA); Columbia University (Bachelor's degree)",
      "Headline": "Founder, Laani | Ex-Harvard Business School, Ex-Columbia"
    }
  ]
}
```

### Pagination and Result Retrieval
- Add `?wait=true` to get results in the same response
- Without `wait=true`, you get a job ID and must poll for completion
- Large runs can be paged or downloaded as CSV, JSON, or Excel
- Free API - no charge for results

### Limitations
- Data is limited to founders of venture-funded Indian startups
- LinkedIn profile URLs may not be available for all founders
- Current employment information depends on LinkedIn profile updates
- Some fields may be null if not available

---

## General Notes for Mindcase APIs

### Error Handling
All Mindcase APIs return structured error responses with:
- `error.code` - Error code (e.g., `missing_api_key`, `invalid_api_key`, `insufficient_balance`)
- `error.message` - Human-readable error message
- `error.retryable` (boolean) - Whether the error is retryable

Common HTTP status codes:
- 401 - Authentication errors (missing, invalid, revoked, or expired API key)
- 402 - Insufficient balance in wallet
- 422 - Invalid parameters
- 429 - Rate limited
- 500 - Internal server error

### Rate Limits
- All keys on an account share one set of rate limits
- After 20 failed key attempts in a minute from one address, requests return 429 until the minute passes
- Specific rate limits depend on plan tier

### Job-based Execution
- All APIs use job-based execution model
- With `?wait=true`, response includes results directly
- Without `?wait=true`, response includes a job ID for polling
- Failed jobs cost nothing
- Each finished job states exactly what it charged

### Best Practices
- Store API keys in environment variables (e.g., `MINDCASE_API_KEY`)
- Use `?wait=true` for small, synchronous requests
- Use job polling for large, long-running requests
- Handle all authentication error codes, not just `invalid_api_key`
- Check `error.retryable` before implementing retry logic
