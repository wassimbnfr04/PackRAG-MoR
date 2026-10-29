-- Added to the exact existing legacy schema;new reader only(schema1.3).
CREATE TABLE instruments(id TEXT PRIMARY KEY,payload TEXT NOT NULL);
CREATE TABLE editions(id TEXT PRIMARY KEY,instrument_id TEXT NOT NULL REFERENCES instruments(id),language TEXT NOT NULL,payload TEXT NOT NULL);
CREATE TABLE hierarchy_nodes(id TEXT PRIMARY KEY,parent_id TEXT REFERENCES hierarchy_nodes(id),edition_id TEXT NOT NULL REFERENCES editions(id),payload TEXT NOT NULL);
CREATE TABLE unit_versions(id TEXT PRIMARY KEY,edition_id TEXT NOT NULL REFERENCES editions(id),article INTEGER NOT NULL UNIQUE,payload TEXT NOT NULL);
CREATE TABLE units(id TEXT PRIMARY KEY,article_id TEXT NOT NULL REFERENCES unit_versions(id),chunk_id TEXT NOT NULL UNIQUE REFERENCES chunks(chunk_id),payload TEXT NOT NULL);
CREATE TABLE search_cards(id TEXT PRIMARY KEY,unit_id TEXT NOT NULL UNIQUE REFERENCES units(id),payload TEXT NOT NULL);
CREATE TABLE search_vectors(vector_row INTEGER PRIMARY KEY,vector_id TEXT NOT NULL UNIQUE,unit_id TEXT NOT NULL REFERENCES units(id),kind TEXT NOT NULL CHECK(kind IN ('unit','summary','question')),payload TEXT NOT NULL);
CREATE TABLE typed_relations(id TEXT PRIMARY KEY,from_article_id TEXT NOT NULL REFERENCES unit_versions(id),target_article_id TEXT REFERENCES unit_versions(id),payload TEXT NOT NULL);
CREATE TABLE lexicon(id TEXT PRIMARY KEY,payload TEXT NOT NULL);
CREATE TABLE topics(id TEXT PRIMARY KEY,payload TEXT NOT NULL);
CREATE TABLE topic_members(topic_id TEXT NOT NULL REFERENCES topics(id),article_id TEXT NOT NULL REFERENCES unit_versions(id),role TEXT NOT NULL CHECK(role IN ('core','related')),PRIMARY KEY(topic_id,article_id));
CREATE TABLE rule_cards(id TEXT PRIMARY KEY,article_id TEXT NOT NULL UNIQUE REFERENCES unit_versions(id),payload TEXT NOT NULL);
