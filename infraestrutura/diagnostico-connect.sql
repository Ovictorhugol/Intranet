SELECT r.rolname AS perfil,
       CASE WHEN a.grantee = 0 THEN 'PUBLIC'
            WHEN a.grantee = r.oid THEN 'direta'
            ELSE 'herdada' END AS origem,
       count(DISTINCT d.oid) AS bancos
FROM pg_database d
CROSS JOIN pg_roles r
CROSS JOIN LATERAL aclexplode(
  coalesce(d.datacl, acldefault('d', d.datdba))
) a
WHERE r.rolname IN ('intranet_app', 'intranet_migrator')
  AND d.datallowconn AND NOT d.datistemplate
  AND d.datname <> current_database()
  AND a.privilege_type = 'CONNECT'
  AND CASE WHEN a.grantee = 0 THEN true
           ELSE pg_has_role(r.oid, a.grantee, 'USAGE') END
GROUP BY 1, 2 ORDER BY 1, 2;
