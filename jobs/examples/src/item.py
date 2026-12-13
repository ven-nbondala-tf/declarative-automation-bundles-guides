# Databricks notebook source
dbutils.widgets.text("item", "")
dbutils.notebook.exit("item=" + dbutils.widgets.get("item"))
