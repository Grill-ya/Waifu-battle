-- ══════════════════════════════════════════════════════════════════════════════
-- WAIFU BATTLE DATABASE SCHEMA
-- ══════════════════════════════════════════════════════════════════════════════

-- Table: waifus
CREATE TABLE IF NOT EXISTS waifus (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    serie VARCHAR(255) NOT NULL,
    altezza VARCHAR(50),
    peso VARCHAR(50),
    misure VARCHAR(50),
    doppiatrice VARCHAR(255),
    personalita TEXT,
    curiosita TEXT,
    birthday VARCHAR(50),
    immagine_url TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Table: tournaments
CREATE TABLE IF NOT EXISTS tournaments (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(255) NOT NULL,
    waifu_ids INTEGER[] NOT NULL,
    stato VARCHAR(50) DEFAULT 'setup', -- setup, active, completed
    round_corrente INTEGER DEFAULT 0,
    bye_corrente INTEGER REFERENCES waifus(id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Table: battles
CREATE TABLE IF NOT EXISTS battles (
    id SERIAL PRIMARY KEY,
    torneo_id INTEGER REFERENCES tournaments(id) ON DELETE CASCADE,
    round INTEGER NOT NULL,
    waifu1_id INTEGER REFERENCES waifus(id) ON DELETE CASCADE,
    waifu2_id INTEGER REFERENCES waifus(id) ON DELETE CASCADE,
    vincitore_id INTEGER REFERENCES waifus(id) ON DELETE SET NULL,
    stato VARCHAR(50) DEFAULT 'pending', -- pending, active, completed
    ora_inizio TIMESTAMP,
    ora_fine TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Table: votes
CREATE TABLE IF NOT EXISTS votes (
    id SERIAL PRIMARY KEY,
    battaglia_id INTEGER REFERENCES battles(id) ON DELETE CASCADE,
    user_email VARCHAR(255) NOT NULL,
    waifu_id INTEGER REFERENCES waifus(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(battaglia_id, user_email) -- One vote per user per battle (can be updated)
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_battles_stato ON battles(stato);
CREATE INDEX IF NOT EXISTS idx_tournaments_stato ON tournaments(stato);
CREATE INDEX IF NOT EXISTS idx_votes_battaglia ON votes(battaglia_id);
CREATE INDEX IF NOT EXISTS idx_votes_user ON votes(user_email);

-- ══════════════════════════════════════════════════════════════════════════════
-- STORAGE BUCKET
-- ══════════════════════════════════════════════════════════════════════════════
-- Create a storage bucket named "waifus" in the Supabase dashboard
-- Set it to public so images can be displayed
-- Path: Storage > Create bucket > Name: "waifus" > Public: Yes
