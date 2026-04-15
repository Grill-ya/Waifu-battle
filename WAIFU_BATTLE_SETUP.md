# Waifu Battle - Setup Guide

## 1. Supabase Database Setup

### Create Tables
1. Go to your Supabase project dashboard
2. Navigate to **SQL Editor**
3. Copy and paste the contents of `supabase_waifu_tables.sql`
4. Click **Run** to create all tables

### Create Storage Bucket
1. Go to **Storage** in Supabase dashboard
2. Click **Create bucket**
3. Name: `waifus`
4. Set to **Public** (so images can be displayed)
5. Click **Create**

## 2. Admin Configuration

Edit `utils/waifu_db.py` and change the admin email:

```python
ADMIN_EMAIL = "your-admin-email@example.com"
```

Replace with your actual email address that you use to login.

## 3. How to Use

### For Admins:

1. Login with your admin email
2. You'll see an **Admin Panel** button in the sidebar
3. Go to **Gestione Waifus** tab:
   - Create waifus by filling the form
   - Upload images (jpg, png, webp)
   - Fill in all details (name, series, height, etc.)
4. Go to **Gestione Torneo** tab:
   - Select 8, 12, or 16 waifus
   - Create the tournament
   - Note the tournament ID
   - Click **Avvia Torneo** with the ID to start

### For Users:

1. Login normally
2. Go to **Dashboard**
3. Select **🎮 Waifu Battle** from the dropdown
4. Vote for your favorite waifu
5. You can change your vote anytime before the 24h timer ends
6. Live percentages update automatically

## 4. Tournament Flow

- Admin creates tournament with 8/12/16 waifus
- Admin starts the tournament
- First battle begins (24h timer)
- Users vote
- After 24h, battle closes automatically
- Winner advances, next battle starts automatically
- Process repeats until a final winner

## 5. Features

- ✅ 24h voting period per battle
- ✅ Live vote percentages
- ✅ Users can change votes anytime
- ✅ Waifu info cards (click to expand)
- ✅ Auto-refresh every 60 seconds
- ✅ Swiss-style bracket (8/12/16 participants)
- ✅ Admin-only tournament management
- ✅ Reusable waifu database

## 6. Troubleshooting

**Images not showing:**
- Check that the `waifus` storage bucket is set to **Public**
- Verify the bucket name is exactly `waifus`

**Can't create tournament:**
- Make sure you have at least 8 waifus created
- Select exactly 8, 12, or 16 waifus

**Admin panel not visible:**
- Verify your email matches `ADMIN_EMAIL` in `utils/waifu_db.py`
- Logout and login again
