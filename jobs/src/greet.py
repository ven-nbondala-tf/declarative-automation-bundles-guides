# Databricks notebook source
dbutils.widgets.text("greeting", "hello")
print(dbutils.widgets.get("greeting"), "from dab-jobs")
