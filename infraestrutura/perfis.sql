DO $setup$
BEGIN
  IF current_database() <> 'intranet' OR current_user <> 'postgres' THEN
    RAISE EXCEPTION 'Confira o banco e o usuario';
  END IF;
  CREATE ROLE intranet_app NOLOGIN;
  CREATE ROLE intranet_migrator NOLOGIN;
  CREATE SCHEMA intranet;
  REVOKE ALL ON SCHEMA intranet FROM PUBLIC;
  GRANT USAGE ON SCHEMA intranet TO intranet_app;
  GRANT USAGE, CREATE ON SCHEMA intranet TO intranet_migrator;
  ALTER ROLE intranet_app IN DATABASE intranet SET search_path = intranet;
  ALTER ROLE intranet_migrator IN DATABASE intranet SET search_path = intranet;
END
$setup$;

SELECT rolname, rolcanlogin AS login,
       has_schema_privilege(r.oid, 'intranet', 'CREATE') AS cria,
       has_schema_privilege(r.oid, 'public', 'CREATE') AS cria_public,
       (SELECT count(*) FROM pg_database d
        WHERE datallowconn AND NOT datistemplate AND datname <> current_database()
          AND has_database_privilege(r.oid, d.oid, 'CONNECT')) AS outros_bancos
FROM pg_roles r
WHERE rolname IN ('intranet_app', 'intranet_migrator');
