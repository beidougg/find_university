#!/bin/bash
set -e

su - postgres -c "psql -f /mnt/e/code/github/find_university/scripts/setup_pg.sql"
su - postgres -c "psql -c '\du'"

sed -i "s/#listen_addresses = 'localhost'/listen_addresses = '*'/" /etc/postgresql/16/main/postgresql.conf
echo "host all all 0.0.0.0/0 scram-sha-256" >> /etc/postgresql/16/main/pg_hba.conf

pg_ctlcluster 16 main restart

echo "PostgreSQL setup complete."
