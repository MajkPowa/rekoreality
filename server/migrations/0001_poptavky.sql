CREATE TABLE poptavky (
  cislo TEXT PRIMARY KEY NOT NULL,
  prijato_utc TEXT NOT NULL DEFAULT (datetime('now')),
  stav TEXT NOT NULL DEFAULT 'Nová',
  jmeno TEXT NOT NULL,
  telefon TEXT NOT NULL,
  obec TEXT NOT NULL,
  vztah TEXT NOT NULL,
  poznamka TEXT NOT NULL,
  souhlas_verze TEXT NOT NULL,
  id TEXT NOT NULL UNIQUE
);
CREATE INDEX poptavky_datum ON poptavky(prijato_utc);
