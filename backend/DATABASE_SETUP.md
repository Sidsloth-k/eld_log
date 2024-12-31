# Database Setup Guide

This project supports three database types: SQLite (default), MySQL, and PostgreSQL. You can switch between them using environment variables.

## Environment Variables

Create a `.env` file in the project root with the following variables:

### Option 1: DATABASE_URL (Recommended for Production/Cloud)

The `DATABASE_URL` takes priority over individual parameters and is the recommended approach for production and cloud deployments.

#### SQLite
```env
DATABASE_URL=sqlite:///db.sqlite3
```

#### MySQL
```env
DATABASE_URL=mysql://root:password@localhost:3306/eld_log_db
```

#### PostgreSQL (Local)
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/eld_log_db
```

#### Supabase (PostgreSQL Cloud)
```env
DATABASE_URL=postgresql://postgres:your_password@db.your_project_ref.supabase.co:5432/postgres
```

#### Heroku (Auto-provided)
```env
# DATABASE_URL is automatically provided by Heroku
# No additional configuration needed
```

#### Railway (Auto-provided)
```env
# DATABASE_URL is automatically provided by Railway
# No additional configuration needed
```

### Option 2: Individual Parameters (Fallback)

Use individual parameters when you prefer more granular control or when DATABASE_URL is not available.

#### For SQLite (Default)
```env
DATABASE_TYPE=sqlite
```

#### For MySQL (XAMPP)
```env
DATABASE_TYPE=mysql
MYSQL_DATABASE=eld_log_db
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_HOST=localhost
MYSQL_PORT=3306
```

#### For PostgreSQL (Local)
```env
DATABASE_TYPE=postgresql
POSTGRES_DATABASE=eld_log_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_postgres_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

## Setup Instructions

### 1. SQLite (Default - No Setup Required)
SQLite is the default database and requires no additional setup.

### 2. MySQL with XAMPP

1. **Install XAMPP** and start MySQL service
2. **Create database**:
   ```sql
   CREATE DATABASE eld_log_db;
   ```
3. **Set environment variables** in `.env`:
   ```env
   DATABASE_TYPE=mysql
   MYSQL_DATABASE=eld_log_db
   MYSQL_USER=root
   MYSQL_PASSWORD=
   MYSQL_HOST=localhost
   MYSQL_PORT=3306
   ```
4. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

### 3. PostgreSQL (Local)

1. **Install PostgreSQL** locally
2. **Create database**:
   ```sql
   CREATE DATABASE eld_log_db;
   ```
3. **Set environment variables** in `.env`:
   ```env
   DATABASE_TYPE=postgresql
   POSTGRES_DATABASE=eld_log_db
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=your_password
   POSTGRES_HOST=localhost
   POSTGRES_PORT=5432
   ```
4. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

### 4. Supabase (PostgreSQL Cloud)

1. **Create Supabase account** at https://supabase.com
2. **Create new project**
3. **Get connection details** from Project Settings > Database
4. **Set environment variables** in `.env`:
   ```env
   DATABASE_TYPE=postgresql
   POSTGRES_DATABASE=your_supabase_db_name
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=your_supabase_password
   POSTGRES_HOST=db.your_project_ref.supabase.co
   POSTGRES_PORT=5432
   ```
5. **Run migrations**:
   ```bash
   python manage.py migrate
   ```

## Database Management Commands

### Test Database Configuration
```bash
python test_db_config.py
```

### Run Migrations
```bash
python manage.py migrate
```

### Create Superuser
```bash
python manage.py createsuperuser
```

### Check Database Connection
```bash
python manage.py check --database default
```

### Database Management Script
```bash
python manage_db.py
```

## Switching Between Databases

To switch between databases, simply change the `DATABASE_TYPE` environment variable in your `.env` file and restart your Django application.

## Troubleshooting

### MySQL Issues
- Ensure MySQL service is running
- Check user permissions
- Verify database exists
- Check firewall settings

### PostgreSQL Issues
- Ensure PostgreSQL service is running
- Check user permissions
- Verify database exists
- Check connection string format

### Supabase Issues
- Verify project is active
- Check connection string format
- Ensure database is not paused
- Check IP restrictions

## Security Notes

- Never commit `.env` files to version control
- Use strong passwords for production databases
- Consider using connection pooling for production
- Enable SSL for production PostgreSQL connections
