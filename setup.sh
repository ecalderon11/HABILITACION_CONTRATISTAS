#!/bin/bash
docker build -t i_odoo_habilitacion_contratista:16.0 -f Dockerfile_odoo .
docker build -t i_postgres_habilitacion_contratista:13 -f Dockerfile_postgres . 
mkdir ./addons/Habilitacion_contratistas/static/tmp/
sudo chmod 777 ./addons/Habilitacion_contratistas/static/tmp/
docker-compose up -d