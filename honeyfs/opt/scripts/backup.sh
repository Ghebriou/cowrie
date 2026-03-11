#!/bin/bash
echo "[*] Starting backup"
mysqldump -u root -pProdDB2026 production > /srv/backups/db.sql
tar -czf /srv/backups/web.tar.gz /var/www/html
echo "[*] Backup completed"
