-- Notas de la pizarra. El HTML se guarda ya convertido para no gastar CPU en cada lectura.
CREATE TABLE notas (
  id INTEGER PRIMARY KEY,
  titulo TEXT NOT NULL CHECK (length(trim(titulo)) BETWEEN 1 AND 120),
  categoria TEXT NOT NULL DEFAULT '' CHECK (length(categoria) <= 40),
  cuerpo_md TEXT NOT NULL CHECK (length(cuerpo_md) <= 20000),
  cuerpo_html TEXT NOT NULL,
  publicada INTEGER NOT NULL CHECK (publicada IN (0, 1)),
  creada_en TEXT NOT NULL,
  actualizada_en TEXT NOT NULL
);
