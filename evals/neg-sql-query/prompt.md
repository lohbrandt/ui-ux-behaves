---
max_turns: 4
allowed_tools: [Read, Glob, Grep, Skill]
tags: [negative]
---

Write a PostgreSQL query that returns the ten customers with the highest total order value in 2025.
Tables: customers(id, name) and orders(id, customer_id, total, created_at). Ties should keep the
customer with the lower id first.
