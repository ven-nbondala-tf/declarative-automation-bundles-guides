# Databricks notebook source
dbutils.widgets.text("message", "hello")
dbutils.notebook.exit(dbutils.widgets.get("message"))
