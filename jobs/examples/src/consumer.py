# Databricks notebook source
for name in ("rows", "run_id", "job_id", "region"):
    dbutils.widgets.text(name, "")
values = {name: dbutils.widgets.get(name) for name in ("rows", "run_id", "job_id", "region")}
dbutils.notebook.exit(str(values))
