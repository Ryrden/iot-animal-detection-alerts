CREATE EXTENSION pgcrypto;

INSERT INTO users (username, password_hash)
VALUES (
  'admin',
  crypt('admin', gen_salt('bf'))
);
