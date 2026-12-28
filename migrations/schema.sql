CREATE TABLE IF NOT EXISTS leads (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    ref VARCHAR(80) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE,
    created_at VARCHAR(48) NOT NULL, updated_at VARCHAR(48) NOT NULL,
    language VARCHAR(2) NOT NULL, service VARCHAR(40) NOT NULL,
    name VARCHAR(160) NOT NULL, phone VARCHAR(64) NOT NULL, area VARCHAR(240) NOT NULL,
    message TEXT NOT NULL, email VARCHAR(320) NOT NULL DEFAULT '',
    status VARCHAR(16) NOT NULL DEFAULT 'new', note TEXT NOT NULL DEFAULT '',
    revision BIGINT NOT NULL DEFAULT 1,
    INDEX leads_created (created_at, id)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS sessions (
    digest CHAR(64) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
    user VARCHAR(254) NOT NULL, csrf VARCHAR(128) CHARACTER SET ascii NOT NULL,
    expires BIGINT NOT NULL, INDEX sessions_expiry (expires)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS attempts (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    bucket VARCHAR(80) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
    stamp BIGINT NOT NULL, INDEX attempts_bucket (bucket, stamp), INDEX attempts_stamp (stamp)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS attempt_lock (id TINYINT PRIMARY KEY) ENGINE=InnoDB;
INSERT INTO attempt_lock (id) VALUES (1) ON DUPLICATE KEY UPDATE id=id;
CREATE TABLE IF NOT EXISTS office_users (
    email VARCHAR(254) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
    role VARCHAR(8) NOT NULL CHECK (role IN ('admin','member'))
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS office_identity_guard (id TINYINT PRIMARY KEY) ENGINE=InnoDB;
INSERT INTO office_identity_guard (id) VALUES (1) ON DUPLICATE KEY UPDATE id=id;
CREATE INDEX IF NOT EXISTS sessions_user ON sessions (user);
