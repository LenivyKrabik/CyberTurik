CREATE TABLE api_key (
    api_key UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    rights VARCHAR(40) DEFAULT 'regular' NOT NULL,

    CONSTRAINT enum_rights CHECK(rights in ('regular', 'admin'))
)